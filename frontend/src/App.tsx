
import { useEffect, useState } from "react";
import {
  Swords, Search, ShoppingBag, Trophy, Crown, Gem, Gift,
  Flame, ChevronRight, Zap, Target, Shield, User, Home,
  Users, Sparkles, Bell, ArrowUpRight, Coins, Star,
  RefreshCw, X, Check, Loader2, Medal
} from "lucide-react";
import { api, type UserProfile, type Mission } from "./api";

type Tab = "home" | "market" | "battle" | "league" | "profile";

const marketItems = [
  { id: 1, name: "Plush Pepe", collection: "Plush Pepe", number: "#1042", price: 1250, rarity: "LEGENDARY", color: "#a77aff", symbol: "🐸" },
  { id: 2, name: "Durov's Cap", collection: "Durov's Cap", number: "#8921", price: 890, rarity: "RARE", color: "#45b9ed", symbol: "🧢" },
  { id: 3, name: "Eternal Rose", collection: "Eternal Rose", number: "#314", price: 2100, rarity: "EPIC", color: "#f276c8", symbol: "🌹" },
  { id: 4, name: "Diamond Ring", collection: "Diamond Ring", number: "#721", price: 1650, rarity: "EPIC", color: "#54d9c0", symbol: "💍" },
];

const choices = [
  { id: "attack", label: "Атака", icon: Swords, beats: "defense" },
  { id: "defense", label: "Защита", icon: Shield, beats: "magic" },
  { id: "magic", label: "Магия", icon: Sparkles, beats: "attack" },
];

const css = `
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');
*{box-sizing:border-box}
.gv{min-height:100vh;background:#090910;color:#f5f2ff;font-family:Inter,system-ui,sans-serif;padding-bottom:100px;max-width:760px;margin:auto}
.gv button{font:inherit;color:inherit;cursor:pointer}
.gv button:disabled{opacity:.5;cursor:not-allowed}
.gv-header{height:66px;padding:0 20px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #ffffff0d;background:#0b0a12}
.gv-brand{display:flex;align-items:center;gap:10px;font-weight:900;letter-spacing:1.5px;font-size:15px}
.gv-logo{width:34px;height:34px;border-radius:11px;background:linear-gradient(145deg,#b38aff,#6538d9);display:grid;place-items:center;font-size:20px;box-shadow:0 4px 20px #8755ff55}
.gv-user{display:flex;align-items:center;gap:9px;color:#bdb7ce;font-size:12px}
.gv-avatar{width:33px;height:33px;border-radius:50%;background:linear-gradient(135deg,#7954d8,#d27dd8);display:grid;place-items:center;font-weight:800;color:white}
.gv-content{padding:23px 17px;animation:gvIn .25s ease}
@keyframes gvIn{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:translateY(0)}}
.gv-eyebrow{font-size:9px;letter-spacing:2px;color:#9b83d5;font-weight:800}
.gv-title{font-size:27px;font-weight:900;letter-spacing:-1px;margin:6px 0}
.gv-subtitle{font-size:12px;color:#858095;line-height:1.6;margin:5px 0 0}
.gv-gradient{background:linear-gradient(100deg,#fff,#bda2ff);background-clip:text;-webkit-background-clip:text;color:transparent}
.gv-balance{margin-top:22px;border:1px solid #8e64e54a;border-radius:20px;padding:20px;background:radial-gradient(ellipse at 90% 0%,#7747bd45,transparent 55%),linear-gradient(135deg,#201634,#13111f 65%);position:relative;overflow:hidden}
.gv-balance:after{content:"";position:absolute;width:170px;height:170px;border:1px solid #ffffff0c;border-radius:50%;right:-65px;top:-85px;box-shadow:0 0 0 20px #ffffff05,0 0 0 40px #ffffff04}
.gv-balance-label{font-size:10px;letter-spacing:1.5px;color:#b7a9ce;font-weight:700;display:flex;justify-content:space-between}
.gv-balance-value{font-size:37px;font-weight:900;margin:13px 0 15px;letter-spacing:-1.5px}
.gv-balance-value small{font-size:12px;color:#b6a4d5;letter-spacing:0;font-weight:600}
.gv-stats{display:flex;gap:22px;flex-wrap:wrap}
.gv-stat{display:flex;align-items:center;gap:7px;color:#c5bbd7;font-size:11px}
.gv-stat svg{color:#bd9aff}
.gv-section{margin-top:27px}
.gv-section-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:14px}
.gv-section-head h2{font-size:17px;margin:5px 0 0;font-weight:800}
.gv-link{border:0;background:none;color:#b69aff;font-size:11px}
.gv-grid{display:grid;grid-template-columns:1fr 1fr;gap:11px}
.gv-mode{position:relative;text-align:left;border:1px solid #ffffff12;background:linear-gradient(145deg,#191725,#111019);border-radius:16px;padding:15px;min-height:137px;overflow:hidden}
.gv-mode:after{content:"";position:absolute;width:100px;height:100px;border-radius:50%;background:var(--mc);filter:blur(55px);opacity:.2;right:-30px;top:10px}
.gv-mode-icon{width:37px;height:37px;border-radius:12px;background:color-mix(in srgb,var(--mc) 18%,transparent);color:var(--mc);display:grid;place-items:center;margin-bottom:15px}
.gv-mode strong{display:block;font-size:13px;position:relative;z-index:1}
.gv-mode small{display:block;color:#888397;font-size:10px;margin-top:5px;line-height:1.5;position:relative;z-index:1}
.gv-mode-arrow{position:absolute;right:12px;bottom:13px;color:#777085}
.gv-banner{display:flex;align-items:center;gap:13px;border:1px solid #e6b45c33;border-radius:16px;padding:15px;background:linear-gradient(110deg,#352719,#17131a);margin-top:20px}
.gv-banner-icon{width:43px;height:43px;border-radius:13px;background:#d99a3b24;color:#e8b866;display:grid;place-items:center}
.gv-banner strong{font-size:13px;display:block}
.gv-banner small{font-size:10px;color:#a89a87;display:block;margin-top:4px}
.gv-mission{display:flex;align-items:center;gap:11px;padding:13px;border:1px solid #ffffff10;background:#13121b;border-radius:13px;margin-top:9px}
.gv-mission-icon{width:35px;height:35px;border-radius:10px;background:#8e66dc20;color:#b69aff;display:grid;place-items:center;flex-shrink:0}
.gv-mission-main{flex:1;min-width:0}
.gv-mission-main strong{font-size:11px;display:block}
.gv-mission-main small{font-size:9px;color:#827d91;display:block;margin-top:5px}
.gv-progress{height:4px;background:#ffffff12;border-radius:10px;margin-top:8px;overflow:hidden}
.gv-progress>div{height:100%;background:linear-gradient(90deg,#8c5bdf,#d39cff);border-radius:10px}
.gv-reward{font-size:10px;color:#e5c27e;font-weight:800;white-space:nowrap}
.gv-nav{position:fixed;bottom:0;left:0;right:0;max-width:760px;margin:auto;display:flex;justify-content:space-around;padding:11px 5px max(17px,env(safe-area-inset-bottom));background:#100f18f5;border-top:1px solid #ffffff12;backdrop-filter:blur(18px);z-index:10}
.gv-nav button{background:none;border:0;display:flex;flex-direction:column;align-items:center;gap:5px;color:#777285;font-size:9px;min-width:54px}
.gv-nav button.active{color:#c3a2ff}
.gv-nav button.active svg{filter:drop-shadow(0 0 7px #a477ff)}
.gv-panel{border:1px solid #ffffff12;background:#13121b;border-radius:16px;padding:15px;margin-top:13px}
.gv-input{width:100%;background:#191722;border:1px solid #ffffff17;border-radius:11px;padding:12px;color:white;outline:none;font-size:12px}
.gv-primary{border:0;border-radius:12px;padding:13px 17px;background:linear-gradient(100deg,#9663e8,#6940c4);font-size:12px;font-weight:800;display:flex;align-items:center;justify-content:center;gap:8px;box-shadow:0 5px 20px #8654d833}
.gv-secondary{border:1px solid #ffffff1a;border-radius:11px;padding:11px 14px;background:#ffffff08;font-size:11px;font-weight:700}
.gv-card-grid{display:grid;grid-template-columns:1fr 1fr;gap:11px;margin-top:15px}
.gv-item{border:1px solid #ffffff12;background:#14121d;border-radius:16px;overflow:hidden}
.gv-item-art{height:112px;display:grid;place-items:center;font-size:48px;position:relative;background:radial-gradient(circle at center,var(--ic),#17131f 70%)}
.gv-rarity{position:absolute;left:9px;top:9px;font-size:8px;letter-spacing:1px;font-weight:900;color:var(--ic)}
.gv-item-info{padding:11px}
.gv-item-info strong{font-size:12px;display:block}
.gv-item-info small{color:#827c91;font-size:9px;display:block;margin-top:4px}
.gv-price{font-size:12px;font-weight:800;color:#e8c67f;margin:10px 0}
.gv-item-info button{width:100%;font-size:10px}
.gv-choice{border:1px solid #ffffff18;background:#171520;border-radius:14px;padding:15px 8px;display:flex;flex-direction:column;align-items:center;gap:9px;font-size:11px}
.gv-choice.selected{border-color:#a47af5;background:#8e5de522;color:#d0b4ff}
.gv-choice svg{color:#c2a0ff}
.gv-result{padding:19px;text-align:center;border:1px solid #a77aff44;border-radius:17px;background:linear-gradient(145deg,#211735,#13111c);margin-top:17px}
.gv-result-icon{font-size:42px;margin-bottom:8px}
.gv-result h3{margin:5px 0;font-size:19px}
.gv-result p{font-size:11px;color:#aaa1b8;line-height:1.6}
.gv-leader{display:flex;align-items:center;gap:12px;padding:13px;border-bottom:1px solid #ffffff0c}
.gv-rank{width:27px;height:27px;display:grid;place-items:center;border-radius:9px;background:#ffffff0b;font-size:11px;font-weight:800;color:#d6c6fa}
.gv-leader-name{flex:1;font-size:12px;font-weight:700}
.gv-leader-score{font-size:11px;color:#e7c37c;font-weight:800}
.gv-profile-head{text-align:center;padding:24px 10px}
.gv-profile-avatar{width:76px;height:76px;border-radius:25px;margin:auto auto 13px;background:linear-gradient(135deg,#a77aff,#6135bd);display:grid;place-items:center;font-size:31px;font-weight:900;box-shadow:0 0 35px #8d5be644}
.gv-profile-head h2{font-size:19px;margin:0}
.gv-profile-head p{font-size:11px;color:#888397}
.gv-error{padding:12px;border:1px solid #ff777733;border-radius:12px;color:#ffaaaa;background:#ff55550d;font-size:11px;margin-top:12px}
.gv-muted{color:#817b90;font-size:11px}
.gv-spinner{animation:gvSpin 1s linear infinite}
@keyframes gvSpin{to{transform:rotate(360deg)}}
@media(min-width:600px){.gv-content{padding:30px}.gv-card-grid{grid-template-columns:repeat(3,1fr)}}
`;

export default function App() {
  const [tab, setTab] = useState<Tab>("home");
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [missions, setMissions] = useState<Mission[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [choice, setChoice] = useState("");
  const [battleResult, setBattleResult] = useState<string | null>(null);
  const [battleBusy, setBattleBusy] = useState(false);
  const [claiming, setClaiming] = useState<string | null>(null);
  const [leaderboard, setLeaderboard] = useState<Record<string, unknown>[]>([]);
  const [leagueError, setLeagueError] = useState("");

  const loadData = async () => {
    setLoading(true);
    setError("");
    try {
      const [p, m] = await Promise.all([
        api.getMyProfile(),
        api.getMissions(),
      ]);
      setProfile(p);
      setMissions(m);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Не удалось загрузить данные");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadData();
  }, []);

  useEffect(() => {
    if (tab !== "league") return;
    let cancelled = false;
    api.getLeaderboard().then((data) => {
      if (!cancelled) {
        setLeaderboard(data);
        setLeagueError("");
      }
    }).catch((e) => {
      if (!cancelled) setLeagueError(e instanceof Error ? e.message : "Ошибка загрузки рейтинга");
    });
    return () => { cancelled = true; };
  }, [tab]);

  const claim = async (id: string) => {
    setClaiming(id);
    setError("");
    try {
      await api.claimMission(id);
      const updated = await api.getMissions();
      setMissions(updated);
      const p = await api.getMyProfile();
      setProfile(p);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Не удалось получить награду");
    } finally {
      setClaiming(null);
    }
  };

  const playBattle = () => {
    if (!choice || battleBusy) return;
    setBattleBusy(true);
    const opponent = choices[Math.floor(Math.random() * choices.length)];
    const mine = choices.find((c) => c.id === choice)!;
    const result = mine.id === opponent.id
      ? "Ничья"
      : mine.beats === opponent.id ? "Победа!" : "Поражение";
    setBattleResult(`${result}|${mine.label}|${opponent.label}`);
    setBattleBusy(false);
  };

  const coins = profile?.balance?.coins ?? 0;
  const gems = profile?.balance?.gems ?? 0;
  const displayName = profile?.display_name || profile?.first_name || "Игрок";
  const filteredItems = marketItems.filter((item) =>
    `${item.name} ${item.collection}`.toLowerCase().includes(search.toLowerCase())
  );

  const renderHome = () => (
    <>
      <div className="gv-eyebrow">WELCOME TO YOUR UNIVERSE</div>
      <h1 className="gv-title" style={{fontSize:32}}>GIFT<span className="gv-gradient">VERSE</span></h1>
      <p className="gv-subtitle">Твоя коллекция. Твои правила.</p>

      <div className="gv-balance">
        <div className="gv-balance-label">ТВОЙ БАЛАНС <Gem size={17}/></div>
        <div className="gv-balance-value">{coins.toLocaleString("ru-RU")} <small>G-Coins</small></div>
        <div className="gv-stats">
          <div className="gv-stat"><Sparkles size={15}/> {gems.toLocaleString("ru-RU")} G-Gems</div>
          <div className="gv-stat"><Shield size={15}/> Уровень {profile?.level ?? 1}</div>
        </div>
      </div>

      <div className="gv-section">
        <div className="gv-section-head">
          <div><div className="gv-eyebrow">EXPLORE THE WORLD</div><h2>Игровые режимы</h2></div>
          <Sparkles color="#b69aff" size={20}/>
        </div>
        <div className="gv-grid">
          {[
            {id:"battle" as Tab,title:"Gift Battle",desc:"Сражайся с игроками",icon:Swords,color:"#a77aff"},
            {id:"market" as Tab,title:"Gift Market",desc:"Коллекции и подарки",icon:ShoppingBag,color:"#ffb45e"},
            {id:"home" as Tab,title:"Gift Hunt",desc:"Задания и награды",icon:Target,color:"#45d5a5"},
            {id:"league" as Tab,title:"Gift League",desc:"Твой путь к вершине",icon:Trophy,color:"#e9bd64"},
          ].map((mode) => {
            const Icon = mode.icon;
            return <button key={mode.id + mode.title} className="gv-mode" style={{"--mc":mode.color} as React.CSSProperties} onClick={() => setTab(mode.id)}>
              <div className="gv-mode-icon"><Icon size={21}/></div>
              <strong>{mode.title}</strong><small>{mode.desc}</small>
              <ChevronRight className="gv-mode-arrow" size={17}/>
            </button>;
          })}
        </div>
      </div>

      <button className="gv-banner" style={{width:"100%",textAlign:"left"}} onClick={() => setTab("league")}>
        <div className="gv-banner-icon"><Trophy size={23}/></div>
        <div style={{flex:1}}><strong>Bronze League</strong><small>Начни путь к вершине рейтинга</small></div>
        <ChevronRight size={19}/>
      </button>

      <div className="gv-section">
        <div className="gv-section-head">
          <div><div className="gv-eyebrow">DAILY ACTIVITY</div><h2>Ежедневные задания</h2></div>
          <Flame color="#ff9e61" size={21}/>
        </div>
        {missions.length ? missions.slice(0,4).map((m) => (
          <div className="gv-mission" key={m.id}>
            <div className="gv-mission-icon"><Target size={17}/></div>
            <div className="gv-mission-main">
              <strong>{m.title}</strong>
              <small>{m.progress}/{m.target} · {m.status}</small>
              <div className="gv-progress"><div style={{width:`${Math.min(100,m.progress_percent || 0)}%`}}/></div>
            </div>
            <div className="gv-reward">+{m.reward?.coins ?? 0} <Coins size={12}/></div>
          </div>
        )) : <div className="gv-panel gv-muted">{loading ? "Загружаем задания..." : "Задания пока недоступны"}</div>}
      </div>
    </>
  );

  const renderMarket = () => (
    <>
      <div className="gv-eyebrow">COLLECT • TRADE • DISCOVER</div>
      <h1 className="gv-title">Gift <span className="gv-gradient">Market</span></h1>
      <p className="gv-subtitle">Мир коллекционных подарков.</p>
      <div style={{position:"relative",marginTop:20}}>
        <Search size={17} style={{position:"absolute",left:13,top:12,color:"#8e879d"}}/>
        <input className="gv-input" style={{paddingLeft:40}} placeholder="Найти подарок или коллекцию..." value={search} onChange={(e)=>setSearch(e.target.value)}/>
      </div>
      <div className="gv-panel" style={{display:"flex",justifyContent:"space-between",alignItems:"center"}}>
        <div><div className="gv-eyebrow">MARKETPLACE</div><strong style={{fontSize:13}}>Витрина GIFTVERSE</strong></div>
        <span className="gv-muted">{filteredItems.length} предмета</span>
      </div>
      <div className="gv-card-grid">
        {filteredItems.map((item)=>(
          <div className="gv-item" key={item.id}>
            <div className="gv-item-art" style={{"--ic":item.color} as React.CSSProperties}>
              <span>{item.symbol}</span><span className="gv-rarity">{item.rarity}</span>
            </div>
            <div className="gv-item-info">
              <strong>{item.name}</strong><small>{item.collection} · {item.number}</small>
              <div className="gv-price">{item.price.toLocaleString("ru-RU")} G-Coins</div>
              <button className="gv-secondary" disabled>Скоро на рынке</button>
            </div>
          </div>
        ))}
      </div>
      <p className="gv-muted" style={{marginTop:15,lineHeight:1.6}}>Это демонстрационная витрина. Реальные объявления и сделки подключим к серверу отдельно. Эти предметы не выставлены на продажу.</p>
    </>
  );

  const renderBattle = () => (
    <>
      <div className="gv-eyebrow">PLAYER VS PLAYER</div>
      <h1 className="gv-title">Gift <span className="gv-gradient">Battle</span></h1>
      <p className="gv-subtitle">Тренировочная битва. Выбери тактику и победи соперника.</p>
      <div className="gv-panel" style={{textAlign:"center",padding:22,marginTop:20}}>
        <div style={{display:"flex",justifyContent:"space-around",alignItems:"center"}}>
          <div><div className="gv-profile-avatar" style={{width:55,height:55,fontSize:23}}>G</div><strong style={{fontSize:11}}>Ты</strong></div>
          <div style={{fontSize:21,fontWeight:900,color:"#ad8af4"}}>VS</div>
          <div><div className="gv-profile-avatar" style={{width:55,height:55,fontSize:23,background:"linear-gradient(135deg,#d58a70,#873d75)"}}>?</div><strong style={{fontSize:11}}>Соперник</strong></div>
        </div>
        <div className="gv-eyebrow" style={{marginTop:25}}>ВЫБЕРИ СВОЁ ДЕЙСТВИЕ</div>
        <div style={{display:"grid",gridTemplateColumns:"repeat(3,1fr)",gap:9,marginTop:13}}>
          {choices.map((c)=>{
            const Icon=c.icon;
            return <button key={c.id} className={`gv-choice ${choice===c.id?"selected":""}`} onClick={()=>{setChoice(c.id);setBattleResult(null)}}>
              <Icon size={24}/>{c.label}
            </button>;
          })}
        </div>
        <button className="gv-primary" style={{width:"100%",marginTop:17}} disabled={!choice || battleBusy} onClick={playBattle}>
          {battleBusy?<Loader2 className="gv-spinner" size={17}/>:"Начать тренировочную битву"} <Swords size={17}/>
        </button>
      </div>
      {battleResult && (() => {
        const [result,mine,opponent]=battleResult.split("|");
        return <div className="gv-result">
          <div className="gv-result-icon">{result==="Победа!"?"🏆":result==="Ничья"?"⚔️":"🛡️"}</div>
          <h3>{result}</h3>
          <p>Твой выбор: {mine}<br/>Выбор соперника: {opponent}</p>
          <button className="gv-secondary" onClick={()=>{setBattleResult(null);setChoice("")}}>Сыграть ещё раз</button>
        </div>;
      })()}
      <p className="gv-muted" style={{marginTop:14,lineHeight:1.6}}>Это локальная тренировочная мини-игра. Она не создаёт серверный матч и не меняет рейтинг или баланс.</p>
    </>
  );

  const renderLeague = () => (
    <>
      <div className="gv-eyebrow">CLIMB THE RANKS</div>
      <h1 className="gv-title">Gift <span className="gv-gradient">League</span></h1>
      <p className="gv-subtitle">Соревнуйся и поднимайся в рейтинге.</p>
      <div className="gv-balance" style={{marginTop:20}}>
        <div className="gv-balance-label">ТВОЯ ЛИГА <Trophy size={18}/></div>
        <div className="gv-balance-value" style={{fontSize:28}}>Bronze League</div>
        <div className="gv-stats"><div className="gv-stat"><Medal size={15}/> Уровень {profile?.level ?? 1}</div><div className="gv-stat"><Zap size={15}/> {profile?.experience ?? 0} XP</div></div>
      </div>
      <div className="gv-section-head" style={{marginTop:25}}><h2>Таблица лидеров</h2><Trophy color="#e9bd64"/></div>
      <div className="gv-panel" style={{padding:5}}>
        {leagueError && <div className="gv-error">{leagueError}</div>}
        {leaderboard.length ? leaderboard.map((row,index)=>{
          const name=String(row.display_name ?? row.username ?? row.first_name ?? `Игрок ${index+1}`);
          const score=Number(row.rating ?? row.score ?? row.points ?? 0);
          return <div className="gv-leader" key={String(row.telegram_id ?? index)}>
            <div className="gv-rank">{index+1}</div><div className="gv-leader-name">{name}</div><div className="gv-leader-score">{score} XP</div>
          </div>;
        }) : <div className="gv-muted" style={{padding:17,textAlign:"center"}}>Рейтинг пока пуст или недоступен.</div>}
      </div>
    </>
  );

  const renderProfile = () => (
    <>
      <div className="gv-eyebrow">YOUR IDENTITY</div>
      <h1 className="gv-title">Мой <span className="gv-gradient">профиль</span></h1>
      <div className="gv-panel gv-profile-head">
        <div className="gv-profile-avatar">{displayName.slice(0,1).toUpperCase()}</div>
        <h2>{displayName}</h2>
        <p>{profile?.username ? `@${profile.username}` : "Игрок GIFTVERSE"}</p>
        <div className="gv-stats" style={{justifyContent:"center",marginTop:17}}>
          <div className="gv-stat"><Shield size={15}/> Уровень {profile?.level ?? 1}</div>
          <div className="gv-stat"><Zap size={15}/> {profile?.experience ?? 0} XP</div>
        </div>
      </div>
      <div className="gv-grid" style={{marginTop:12}}>
        <div className="gv-panel"><div className="gv-eyebrow">BALANCE</div><div style={{fontSize:21,fontWeight:900,marginTop:9}}>{coins.toLocaleString("ru-RU")}</div><small className="gv-muted">G-Coins</small></div>
        <div className="gv-panel"><div className="gv-eyebrow">GEMS</div><div style={{fontSize:21,fontWeight:900,marginTop:9}}>{gems.toLocaleString("ru-RU")}</div><small className="gv-muted">G-Gems</small></div>
      </div>
      <button className="gv-secondary" style={{width:"100%",marginTop:15,display:"flex",justifyContent:"center",gap:8}} onClick={()=>void loadData()}><RefreshCw size={15}/> Обновить профиль</button>
    </>
  );

  const nav = [
    {id:"home" as Tab,label:"Главная",icon:Home},
    {id:"market" as Tab,label:"Маркет",icon:ShoppingBag},
    {id:"battle" as Tab,label:"Битва",icon:Swords},
    {id:"league" as Tab,label:"Лига",icon:Trophy},
    {id:"profile" as Tab,label:"Профиль",icon:User},
  ];

  return (
    <>
      <style>{css}</style>
      <main className="gv">
        <header className="gv-header">
          <div className="gv-brand"><div className="gv-logo">G</div> GIFTVERSE</div>
          <button className="gv-user" onClick={()=>setTab("profile")} style={{background:"none",border:0}}>
            <div className="gv-avatar">{displayName.slice(0,1).toUpperCase()}</div>
            <span>{displayName}</span>
          </button>
        </header>

        <div className="gv-content" key={tab}>
          {tab==="home" && renderHome()}
          {tab==="market" && renderMarket()}
          {tab==="battle" && renderBattle()}
          {tab==="league" && renderLeague()}
          {tab==="profile" && renderProfile()}

          {error && <div className="gv-error">{error}</div>}
          {loading && !profile && <div className="gv-panel" style={{display:"flex",alignItems:"center",gap:10}}><Loader2 className="gv-spinner" size={17}/> Подключаем GIFTVERSE...</div>}
        </div>

        <nav className="gv-nav">
          {nav.map((item)=>{
            const Icon=item.icon;
            return <button key={item.id} className={tab===item.id?"active":""} onClick={()=>setTab(item.id)}>
              <Icon size={20}/><span>{item.label}</span>
            </button>;
          })}
        </nav>
      </main>
    </>
  );
}
