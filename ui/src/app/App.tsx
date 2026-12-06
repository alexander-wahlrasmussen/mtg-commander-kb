import { useEffect, useRef, useState } from "react";
import { LAB_TABS, tabHref, useRoute } from "./router";
import { TabBar, ProgressBar } from "../components";
import { getRoster, initMode, mode } from "./data";
import { useBusy } from "./inflight";
import { Home } from "./panels/Home";
import { LabOverview } from "./panels/LabOverview";
import { Gauntlet } from "./panels/Gauntlet";
import { Clocks } from "./panels/Clocks";
import { Locks } from "./panels/Locks";
import { Matchups } from "./panels/Matchups";
import { Championship } from "./panels/Championship";
import { TierList } from "./panels/TierList";
import { AutoBrewer } from "./panels/AutoBrewer";
import { Decks } from "./panels/Decks";
import { Doctor } from "./panels/Doctor";
import { Collection } from "./panels/Collection";
import { Wishlist } from "./panels/Wishlist";
import { DeckPage } from "./panels/DeckPage";
import styles from "./App.module.css";
import { GauntletMark } from "../components/GauntletMark";

// Main sections. The pod comes for the decks; the lab is the owner's bench. "Decks" is the
// chooser (home); "Compare" is the side-by-side table (route id "decks", kept so links hold).
// Two tabs both called deck lists were one page too many (critique F7).
const MAIN_TABS = [
  { id: "home", label: "Decks" },
  { id: "decks", label: "Compare" },
  { id: "lab", label: "Lab" },
];

// Pages inside the Lab section (second row, only shown while in the Lab).
const LAB_PAGES = [
  { id: "lab", label: "Overview" },
  { id: "gauntlet", label: "Gauntlet" },
  { id: "clocks", label: "Clocks" },
  { id: "locks", label: "Locks" },
  { id: "matchups", label: "Matchups" },
  { id: "championship", label: "Championship" },
  { id: "tiers", label: "Tier List" },
  { id: "autobrew", label: "Auto-Brewer" },
  { id: "doctor", label: "Doctor" },
  { id: "collection", label: "Collection" },
  { id: "wishlist", label: "Wishlist" },
];

// Ownership pages: their data is never baked (the static build is a public site),
// so they only exist when the live local server is answering.
const PRIVATE_TABS = new Set(["collection", "wishlist"]);

const SUBTITLES: Record<string, string> = {
  home: "every deck, and how it plays",
  lab: "the owner's bench — results across the whole roster",
  gauntlet: "P(beat the pod) — the race lab",
  clocks: "harvested decap / table kill-curves",
  locks: "deck × lock win-probability lift",
  matchups: "deck × his measured stable — read the spread, not the blend",
  championship: "the 16-deck bracket",
  tiers: "the v2 power ranking — three outcome oracles, score ⊥ winning",
  autobrew: "the owned-pool commander sweep — SCREEN-grade, machine proposes / human vets",
  decks: "every deck's kill turns, side by side",
  doctor: "the roster pre-flight — red means fix it before it hits a table",
  collection: "the card browser",
  wishlist: "the build & swap tracker",
};

export function App() {
  const [ready, setReady] = useState(false);
  const { tab, deck, section } = useRoute();
  const busy = useBusy();
  const [deckNames, setDeckNames] = useState<Record<string, string>>({});
  const headerRef = useRef<HTMLElement>(null);

  useEffect(() => {
    initMode().then(() => setReady(true));
  }, []);

  // deck names for the breadcrumb (the roster bundle is small and cached)
  useEffect(() => {
    if (!ready) return;
    getRoster()
      .then((r) => setDeckNames(Object.fromEntries(r.decks.map((d) => [d.slug, d.name]))))
      .catch(() => { /* breadcrumb falls back to the slug */ });
  }, [ready]);

  // publish the sticky header's height so sticky bars below it can sit under it
  useEffect(() => {
    const el = headerRef.current;
    if (!el) return;
    const ro = new ResizeObserver(() =>
      document.documentElement.style.setProperty("--header-h", `${el.offsetHeight}px`));
    ro.observe(el);
    return () => ro.disconnect();
  }, [ready]);

  // every page names itself in the browser tab (and in a shared link's preview), deck
  // pages by the deck (critique F19)
  useEffect(() => {
    const page = deck
      ? deckNames[deck] ?? "Deck"
      : [...MAIN_TABS, ...LAB_PAGES].find((t) => t.id === tab)?.label;
    const inLabPage = !deck && LAB_TABS.has(tab) && tab !== "lab";
    document.title = page ? `${inLabPage ? `Lab: ${page}` : page} · The Pod Gauntlet` : "The Pod Gauntlet";
  }, [tab, deck, deckNames]);

  // a new page starts at the top (a deck section link scrolls itself, in DeckPage)
  useEffect(() => {
    if (!section) window.scrollTo(0, 0);
  }, [tab, deck, section]);

  if (!ready) return <div className={styles.boot}>loading…</div>;

  const inLab = !deck && LAB_TABS.has(tab);
  const labPages = mode.static ? LAB_PAGES.filter((t) => !PRIVATE_TABS.has(t.id)) : LAB_PAGES;
  const mainActive = deck ? "home" : inLab ? "lab" : tab;

  const subtitle = inLab && mode.static
    ? `static build · precomputed ${mode.manifest?.generated ?? ""}`
    : SUBTITLES[tab] ?? "";

  return (
    <>
      <ProgressBar active={busy} />
      <header ref={headerRef} className={deck ? `${styles.topbar} ${styles.topbarDeck}` : styles.topbar}>
        <div className={styles.topRow}>
          <a className={styles.brand} href={tabHref("home")}>
            <GauntletMark className={styles.logo} />
            <span>
              <span className={styles.h1}>The Pod Gauntlet</span>
              {subtitle && !deck && <span className={styles.subtitle}>{subtitle}</span>}
            </span>
          </a>
          <TabBar tabs={MAIN_TABS} active={mainActive} hrefFor={tabHref} label="Sections" />
        </div>
        {inLab && (
            <div className={styles.subRow}>
              <TabBar tabs={labPages} active={tab} hrefFor={tabHref} variant="sub" label="Lab pages" />
            </div>
        )}
        {deck && (
          <nav className={styles.crumbs} aria-label="Breadcrumb">
            <a href={tabHref("home")}>Decks</a>
            <span aria-hidden="true">›</span>
            <span aria-current="page">{deckNames[deck] ?? deck}</span>
          </nav>
        )}
      </header>

      <main className={styles.main}>
        {deck ? (
          <DeckPage key={deck} slug={deck} section={section} />
        ) : (
          <>
            {tab === "home" && <Home />}
            {tab === "lab" && <LabOverview />}
            {tab === "gauntlet" && <Gauntlet />}
            {tab === "clocks" && <Clocks />}
            {tab === "locks" && <Locks />}
            {tab === "matchups" && <Matchups />}
            {tab === "championship" && <Championship />}
            {tab === "tiers" && <TierList />}
            {tab === "autobrew" && <AutoBrewer />}
            {tab === "decks" && <Decks />}
            {tab === "doctor" && <Doctor />}
            {tab === "collection" && !mode.static && <Collection />}
            {tab === "wishlist" && !mode.static && <Wishlist />}
          </>
        )}
      </main>

      {/* the lab caveat belongs to the lab pages only; the pod pages carry their own wording */}
      {inLab && (
        <footer className={styles.discipline}>
          <strong>Read shapes, not decimals.</strong> Clock curves are unblocked goldfish ceilings;
          disruption is availability, not effectiveness; the durability tiebreak and T_grind are
          judgment. Roster, clocks and scores are read from the knowledge base; the sim tabs run the
          live lab stack.
        </footer>
      )}
    </>
  );
}
