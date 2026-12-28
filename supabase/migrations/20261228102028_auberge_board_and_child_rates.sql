-- Preserve existing half-board reservations and treat their children as the original half-rate category.
ALTER TABLE atlas_trial.website_reservations
  ADD COLUMN board text NOT NULL DEFAULT 'half' CHECK (board IN ('half','full')),
  ADD COLUMN young_children integer NOT NULL DEFAULT 0 CHECK (young_children >= 0 AND young_children <= children);

CREATE FUNCTION atlas_trial.website_stay_amount(
  board text, nights integer, adults integer, children integer, young_children integer
) RETURNS numeric LANGUAGE sql IMMUTABLE STRICT SET search_path TO '' AS $$
  SELECT nights * (CASE board WHEN 'half' THEN 250 WHEN 'full' THEN 350 END)
    * (adults + (children - young_children) / 2.0);
$$;
REVOKE ALL ON FUNCTION atlas_trial.website_stay_amount(text, integer, integer, integer, integer) FROM PUBLIC;

CREATE OR REPLACE FUNCTION atlas_trial.website_reservation(cmd text, p jsonb)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$

<<vars>>
DECLARE r atlas_trial.website_reservations; pref int[]; d1 date; d2 date; adults int; children int; young_children int;
  board text;
  total numeric; phone text; guest text; capacity integer; availability jsonb; received numeric;
  today date := (now() AT TIME ZONE 'Africa/Casablanca')::date;
  manager boolean; holder text; bank text; city_name text;
BEGIN
  IF cmd IN ('list','confirm','decline') THEN
    SELECT EXISTS(SELECT 1 FROM auth.users WHERE id=auth.uid()
      AND lower(email)='imsfraneinfo@gmail.com' AND email_confirmed_at IS NOT NULL AND deleted_at IS NULL) INTO manager;
    IF NOT manager THEN RAISE insufficient_privilege; END IF;
    RETURN atlas_trial.manage_website_reservations(cmd,p);
  END IF;
  IF cmd NOT IN ('submit','status','report') OR cmd IS NULL THEN RAISE insufficient_privilege; END IF;
  SELECT * INTO r FROM atlas_trial.website_reservations x WHERE x.ticket=(p->>'ticket')::uuid FOR UPDATE;
  IF FOUND THEN
    IF cmd='report' AND r.state='held' AND r.expires_at>now() THEN
      UPDATE atlas_trial.website_reservations SET state='review',reported_at=now() WHERE id=r.id RETURNING * INTO r;
    END IF;
    IF r.state IN ('held','review') AND (r.state='review' OR r.expires_at>now()) THEN
      SELECT account_holder,bank_account INTO holder,bank FROM atlas_trial.website_reservation_settings;
    END IF;
    RETURN jsonb_build_object('id',r.id,'state',CASE
        WHEN r.state='held' AND r.expires_at<=now() THEN 'expired' WHEN r.state='queued' AND r.created_at<now()-interval '5 minutes' THEN 'unavailable' ELSE r.state END,
      'arrival',r.arrival,'departure',r.departure,'adults',r.adults,'children',r.children,
      'board',r.board,'young_children',r.young_children,
      'rooms',r.rooms,'total',r.total,'advance',r.advance,'expires_at',r.expires_at,
      'holder',holder,'rib',bank,'has_receipt',r.receipt_at IS NOT NULL);
  END IF;
  IF cmd <> 'submit' THEN RETURN '{"error":"unknown"}'; END IF;
  IF NOT EXISTS(SELECT 1 FROM atlas_trial.website_reservation_settings WHERE bank_account IS NOT NULL) THEN RETURN '{"error":"service"}'; END IF;
  guest:=btrim(p->>'guest');
  city_name:=nullif(btrim(p->>'city'),'');
  IF city_name IS NOT NULL AND length(city_name)>100 THEN RETURN '{"error":"invalid"}'; END IF;
  phone:=regexp_replace(p->>'phone','[[:space:]().-]','','g');
  IF phone ~ '^0[567][0-9]{8}$' THEN phone:='+212'||substr(phone,2); END IF;
  d1:=(p->>'arrival')::date; d2:=(p->>'departure')::date;
  adults:=(p->>'adults')::int; children:=(p->>'children')::int;
  young_children:=coalesce((p->>'young_children')::int,0);
  board:=coalesce(p->>'board','half');
  IF (length(guest) BETWEEN 2 AND 90 AND phone ~ '^\+[1-9][0-9]{7,14}$'
      AND adults BETWEEN 1 AND 28 AND children BETWEEN 0 AND 27 AND young_children BETWEEN 0 AND children
      AND adults+children<=28 AND board IN ('half','full') AND d1>=today AND d2-d1 BETWEEN 1 AND 45
      AND jsonb_typeof(p->'rooms')='array' AND jsonb_array_length(p->'rooms') BETWEEN 1 AND 9
      AND (p->>'ticket')::uuid IS NOT NULL) IS NOT TRUE THEN RETURN '{"error":"invalid"}'; END IF;
  -- Resume only with the unguessable credential previously issued to this browser.
  IF p->>'resume_ticket' IS NOT NULL THEN
    SELECT * INTO r FROM atlas_trial.website_reservations x
    WHERE x.ticket=(p->>'resume_ticket')::uuid AND x.phone=vars.phone
      AND x.arrival=d1 AND x.departure=d2 AND x.adults=vars.adults AND x.children=vars.children
      AND x.young_children=vars.young_children AND x.board=vars.board
      AND (x.state IN ('review','confirming','releasing','confirmed')
        OR x.state='queued' AND x.created_at>now()-interval '5 minutes'
        OR x.state='held' AND x.expires_at>now());
    IF FOUND THEN
      RETURN atlas_trial.website_reservation('status',jsonb_build_object('ticket',r.ticket))
        || '{"resumed":true}'::jsonb;
    END IF;
  END IF;
  IF EXISTS(SELECT 1 FROM atlas_trial.website_reservations x
    WHERE x.phone=vars.phone AND (x.state IN ('review','confirming') OR x.state='held' AND x.expires_at>now())) THEN
    RETURN '{"error":"active"}';
  END IF;
  SELECT array_agg(n ORDER BY n),sum(CASE WHEN n=8 THEN 4 ELSE 3 END)
    INTO pref,capacity FROM (SELECT DISTINCT x::int n FROM jsonb_array_elements_text(p->'rooms') t(x)) picked WHERE n BETWEEN 1 AND 9;
  IF capacity IS NULL OR capacity<adults+children OR cardinality(pref)<>jsonb_array_length(p->'rooms')
    OR cardinality(pref)>adults+children THEN RETURN '{"error":"rooms"}'; END IF;
  availability:=atlas_trial.read_official_availability(d1,d2,adults+children);
  IF availability->>'status'<>'available' THEN RETURN jsonb_build_object('error',availability->>'status'); END IF;
  IF NOT (pref <@ ARRAY(SELECT (x->>'number')::int FROM jsonb_array_elements(availability->'rooms') x)) THEN RETURN '{"error":"rooms"}'; END IF;
  -- Use one short transaction lock for submission limits and idempotent retries.
  PERFORM pg_advisory_xact_lock(189341405);
  IF EXISTS(SELECT 1 FROM atlas_trial.website_reservations x WHERE x.ticket=(p->>'ticket')::uuid) THEN
    RETURN atlas_trial.website_reservation('status',p);
  END IF;
  IF (SELECT count(*) FROM atlas_trial.website_reservations x
      WHERE x.phone=vars.phone AND x.created_at>now()-interval '30 minutes')>=3
    OR (SELECT count(*) FROM atlas_trial.website_reservations x WHERE x.created_at>now()-interval '5 minutes')>=20
    THEN
    RETURN '{"error":"limit"}';
  END IF;
  IF EXISTS(SELECT 1 FROM atlas_trial.website_reservations x
    WHERE x.phone=vars.phone AND (x.state IN ('review','confirming') OR x.state='held' AND x.expires_at>now()
    OR x.state='queued' AND x.created_at>now()-interval '5 minutes')) THEN
    RETURN '{"error":"active"}';
  END IF;
  total:=atlas_trial.website_stay_amount(board,d2-d1,adults,children,young_children);
  INSERT INTO atlas_trial.website_reservations(ticket,guest,phone,city,arrival,departure,adults,children,young_children,board,rooms,total,advance)
  VALUES((p->>'ticket')::uuid,guest,phone,city_name,d1,d2,adults,children,young_children,board,pref,total,
    least(total,greatest(300,(d2-d1)*(adults*25+(children-young_children)*10))))
  RETURNING * INTO r;
  RETURN jsonb_build_object('id',r.id,'state',r.state);
EXCEPTION WHEN invalid_text_representation OR invalid_datetime_format OR datetime_field_overflow OR numeric_value_out_of_range THEN
  RETURN '{"error":"invalid"}';
END;

$function$
