(() => {
  const rates = {half: 250, full: 350};
  const nightsBetween = (arrival, departure) =>
    (Date.parse(departure) - Date.parse(arrival)) / 86400000;
  const todayInMorocco = () => new Intl.DateTimeFormat('sv-SE', {
    timeZone: 'Africa/Casablanca', year: 'numeric', month: '2-digit', day: '2-digit',
  }).format(new Date());
  const total = (board, nights, adults, children, youngChildren) =>
    nights * rates[board] * (adults + (children - youngChildren) / 2);
  const raftingInSeason = date => {
    const month = Number(date.slice(5, 7));
    return month >= 3 && month <= 7;
  };
  window.ImsStay = Object.freeze({rates: Object.freeze(rates), nightsBetween, todayInMorocco, total, raftingInSeason});
})();
