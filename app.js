const API = (window.DELTA_ALGO_CONFIG || {}).API_BASE_URL || "";
const $ = id => document.getElementById(id);
const fmt = v => v == null ? "—" : Number(v).toLocaleString(undefined,{maximumFractionDigits:6});
async function request(path, options={}) {
  const r = await fetch(API + path, options);
  const data = await r.json();
  if (!r.ok) throw new Error(data.detail || "API request failed");
  return data;
}
$("health").onclick = async () => {
  try { const d=await request("/api/health"); $("apiStatus").textContent=d.status.toUpperCase(); }
  catch(e){$("apiStatus").textContent="Unavailable"; alert(e.message);}
};
$("analyze").onclick = async () => {
  const symbol=$("symbol").value.trim().toUpperCase(), res=$("resolution").value;
  $("side").textContent="…"; $("reason").textContent="Fetching public market data and evaluating rules.";
  try {
    const d=await request(`/api/analyze?symbol=${encodeURIComponent(symbol)}&resolution=${res}&lookback_hours=168`);
    const s=d.signal; $("side").textContent=s.side; $("side").className=s.side;
    $("signalState").textContent=s.side; $("reason").textContent=s.reason;
    $("entry").textContent=fmt(s.entry); $("sl").textContent=fmt(s.stop_loss);
    $("tp1").textContent=fmt(s.targets?.[0]); $("tp2").textContent=fmt(s.targets?.[1]);
    $("votes").textContent=`Long votes: ${s.long_votes ?? 0} · Short votes: ${s.short_votes ?? 0} · Candles: ${d.candles_received}`;
    $("strategies").innerHTML=(s.strategy_votes||[]).map(v=>`<div class="vote"><span>${v.strategy}</span><b class="${v.side}">${v.side}</b></div>`).join("");
    $("apiStatus").textContent="CONNECTED";
  } catch(e){$("side").textContent="WAIT";$("reason").textContent=e.message;$("apiStatus").textContent="ERROR";}
};
$("backtest").onclick = async () => {
  const end=Math.floor(Date.now()/1000), days=Math.max(2,Math.min(60,Number($("days").value)||14));
  const body={symbol:$("symbol").value.trim().toUpperCase(),resolution:$("resolution").value,
              start:end-days*86400,end,fee_bps:5,slippage_bps:2};
  $("backtestResult").textContent="Running…";
  try {const d=await request("/api/backtest",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
    $("backtestResult").textContent=JSON.stringify(d,null,2);}
  catch(e){$("backtestResult").textContent="Backtest error: "+e.message;}
};
