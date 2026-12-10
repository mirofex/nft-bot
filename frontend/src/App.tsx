import { useState } from "react";
import {
  Swords,
  Search,
  ShoppingBag,
  Trophy,
  Crown,
  Gem,
  Gift,
  Flame,
  ChevronRight,
  Zap,
  Target,
  Shield,
  User,
  Home,
  Users,
  Sparkles,
  Bell,
} from "lucide-react";

type Tab = "home" | "market" | "battle" | "league" | "profile";

const modes = [
  {
    id: "battle",
    title: "Gift Battle",
    description: "Сражайся коллекциями подарков",
    icon: Swords,
    color: "#9b72ff",
    label: "PVP",
  },
  {
    id: "hunt",
    title: "Gift Hunt",
    description: "Выполняй задания и получай награды",
    icon: Target,
    color: "#32d6a0",
    label: "MISSIONS",
  },
  {
    id: "market",
    title: "Gift Market",
    description: "Изучай коллекции и предметы",
    icon: ShoppingBag,
    color: "#ffb45e",
    label: "MARKET",
  },
  {
    id: "empire",
    title: "Gift Empire",
    description: "Создавай профиль и общайся",
    icon: Crown,
    color: "#f276c8",
    label: "SOCIAL",
  },
];

const missions = [
  { title: "Открой свой профиль", reward: "+50", progress: 0, target: 1 },
  { title: "Сыграй 3 сражения", reward: "+100", progress: 0, target: 3 },
  { title: "Посети Gift Market", reward: "+75", progress: 0, target: 1 },
];

export default function App() {
  const [activeTab, setActiveTab] = useState<Tab>("home");
  const [selectedMode, setSelectedMode] = useState<string | null>(null);

  const openMode = (id: string) => {
    setSelectedMode(id);
    if (id === "market") setActiveTab("market");
    if (id === "battle") setActiveTab("battle");
    if (id === "hunt") setActiveTab("home");
    if (id === "empire") setActiveTab("profile");
  };

  const renderContent = () => {
    if (activeTab === "market") {
      return (
        <section className="placeholder-page">
          <ShoppingBag size={42} />
          <h2>Gift Market</h2>
          <p>Каталог коллекций скоро появится здесь.</p>
        </section>
      );
    }

    if (activeTab === "battle") {
      return (
        <section className="placeholder-page">
          <Swords size={42} />
          <h2>Gift Battle</h2>
          <p>Здесь будет подбор соперников и сражения.</p>
          <button className="primary-button" onClick={() => setSelectedMode("battle")}>
            Найти соперника <ChevronRight size={18} />
          </button>
        </section>
      );
    }

    if (activeTab === "league") {
      return (
        <section className="placeholder-page">
          <Trophy size={42} />
          <h2>Gift League</h2>
          <p>Твой рейтинг и таблица лидеров появятся здесь.</p>
        </section>
      );
    }

    if (activeTab === "profile") {
      return (
        <section className="placeholder-page">
          <User size={42} />
          <h2>Мой профиль</h2>
          <p>Настрой свой профиль GIFTVERSE.</p>
        </section>
      );
    }

    return (
      <>
        <section className="welcome-row">
          <div>
            <div className="eyebrow">WELCOME TO</div>
            <h1>GIFT<span>VERSE</span></h1>
            <p className="welcome-caption">Твоя коллекция. Твои правила.</p>
          </div>
          <button className="icon-button" aria-label="Уведомления">
            <Bell size={20} />
            <span className="notification-dot" />
          </button>
        </section>

        <section className="balance-card">
          <div className="balance-glow" />
          <div className="balance-top">
            <span>ТВОЙ БАЛАНС</span>
            <Gem size={18} />
          </div>
          <div className="balance-value">0 <span>G-Coins</span></div>
          <div className="balance-bottom">
            <div className="balance-stat">
              <Sparkles size={15} />
              <span>0 G-Gems</span>
            </div>
            <div className="balance-stat">
              <Shield size={15} />
              <span>Уровень 1</span>
            </div>
          </div>
        </section>

        <section className="section">
          <div className="section-heading">
            <div>
              <div className="eyebrow">EXPLORE THE WORLD</div>
              <h2>Игровые режимы</h2>
            </div>
            <Sparkles className="heading-sparkle" size={20} />
          </div>

          <div className="mode-grid">
            {modes.map((mode) => {
              const Icon = mode.icon;
              return (
                <button
                  className="mode-card"
                  key={mode.id}
                  onClick={() => openMode(mode.id)}
                  style={{ "--mode-color": mode.color } as React.CSSProperties}
                >
                  <div className="mode-card-top">
                    <div className="mode-icon">
                      <Icon size={22} />
                    </div>
                    <span className="mode-label">{mode.label}</span>
                  </div>
                  <div className="mode-title">{mode.title}</div>
                  <div className="mode-description">{mode.description}</div>
                  <div className="mode-arrow">
                    <ChevronRight size={17} />
                  </div>
                </button>
              );
            })}
          </div>
        </section>

        <section className="league-banner">
          <div className="league-emblem">
            <Trophy size={27} />
          </div>
          <div className="league-info">
            <span>ТВОЯ ЛИГА</span>
            <strong>Bronze League</strong>
            <small>Начни путь к вершине рейтинга</small>
          </div>
          <ChevronRight size={20} />
        </section>

        <section className="section missions-section">
          <div className="section-heading">
            <div>
              <div className="eyebrow">DAILY ACTIVITY</div>
              <h2>Ежедневные задания</h2>
            </div>
            <Flame size={21} className="fire-icon" />
          </div>

          <div className="mission-list">
            {missions.map((mission, index) => (
              <div className="mission-card" key={mission.title}>
                <div className="mission-number">{index + 1}</div>
                <div className="mission-content">
                  <strong>{mission.title}</strong>
                  <div className="mission-progress">
                    <div className="progress-track">
                      <div
                        className="progress-fill"
                        style={{
                          width: `${(mission.progress / mission.target) * 100}%`,
                        }}
                      />
                    </div>
                    <span>{mission.progress}/{mission.target}</span>
                  </div>
                </div>
                <div className="mission-reward">
                  <Zap size={13} />
                  {mission.reward}
                </div>
              </div>
            ))}
          </div>
        </section>

        <section className="collection-banner">
          <div className="collection-art">
            <Gift size={42} />
            <Sparkles size={18} />
          </div>
          <div>
            <span>YOUR COLLECTION</span>
            <h3>Твоя история начинается здесь</h3>
            <p>Собирай подарки и развивай свою коллекцию.</p>
          </div>
        </section>
      </>
    );
  };

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand-mark">
          <div className="brand-symbol">G</div>
          <span>GIFTVERSE</span>
        </div>
        <div className="topbar-user">
          <div className="avatar">G</div>
          <span>Игрок</span>
        </div>
      </header>

      <div className="page-content">{renderContent()}</div>

      <nav className="bottom-nav">
        {[
          { id: "home", label: "Главная", icon: Home },
          { id: "market", label: "Маркет", icon: ShoppingBag },
          { id: "battle", label: "Битва", icon: Swords },
          { id: "league", label: "Лига", icon: Trophy },
          { id: "profile", label: "Профиль", icon: Users },
        ].map((item) => {
          const Icon = item.icon;
          const active = activeTab === item.id;

          return (
            <button
              key={item.id}
              className={`nav-item ${active ? "active" : ""}`}
              onClick={() => setActiveTab(item.id as Tab)}
            >
              <Icon size={20} />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>
    </main>
  );
}

