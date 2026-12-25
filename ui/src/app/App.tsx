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
import a from "./pod.module.css";
import { GauntletMark } from "../components/GauntletMark";

// Main sections. The pod comes for the decks; the lab is the owner's bench. "Decks" is the
// chooser (home); "Compare" is the side-by-side table (route id "decks", kept so links hold).
// Two tabs both called deck lists were one page too many (critique F7).
const POD_TABS = [
  { id: "home", label: "Decks" },
  { id: "decks", label: "Compare" },
];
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

// Lab pages that render their own title
const OWN_HEADING = new Set(["tiers", "autobrew", "doctor", "collection", "wishlist"]);

const SUBTITLES: Record<string, string> = {
  lab: "Results across the whole roster.",
  gauntlet: "How often each deck beats the pod's turn 6 to 7 combo decks.",
  clocks: "How likely each deck is to have killed one player, or the table, by a given turn.",
  locks: "How much each lock piece adds to each deck's chance of winning.",
  matchups: "Every deck against each deck in the opponent's stable.",
  championship: "The whole roster in four pods, then a final, all simulated.",
};

export function App() {
  const [ready, setReady] = useState(false);
  const { tab, deck, section } = useRoute();
  const busy = useBusy();
  const [deckNames, setDeckNames] = useState<Record<string, string>>({});
  const headerRef = useRef<HTMLElement>(null);
  const inLab = !deck && LAB_TABS.has(tab);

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
  }, [ready, inLab]);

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

  // the pod pages are set larger (read at the table); the Lab is denser
  useEffect(() => {
    document.documentElement.dataset.world = inLab ? "lab" : "pod";
  }, [inLab]);

  if (!ready) return <div className={a.loading}>Loading…</div>;

  const labPages = mode.static ? LAB_PAGES.filter((t) => !PRIVATE_TABS.has(t.id)) : LAB_PAGES;
  const mainActive = deck ? "home" : inLab ? "lab" : tab;

  // pages that bring their own heading (pagekit Masthead) don't get the shell's
  const ownHeading = OWN_HEADING.has(tab);

  return (
    <>
      {/* a button, not an #anchor: the address's # belongs to the router */}
      <button type="button" className={a.skip} onClick={() => document.querySelector("main")?.focus()}>Skip the menu</button>
      <ProgressBar active={busy} />
      <header ref={headerRef} data-shell="" className={`${a.bar} ${deck ? a.barDeck : inLab ? a.barLab : ""}`}>
        <div className={a.barRow}>
          <a className={a.brand} href={tabHref("home")} aria-label="The Pod Gauntlet, all decks">
            <GauntletMark />
            <span>The Pod Gauntlet</span>
          </a>
          <nav className={a.barNav} aria-label="Sections">
            {(inLab ? MAIN_TABS : POD_TABS).map((t) => (
              <a key={t.id} href={tabHref(t.id)} aria-current={mainActive === t.id ? "page" : undefined}>{t.label}</a>
            ))}
          </nav>
        </div>
        {inLab && <TabBar tabs={labPages} active={tab} hrefFor={tabHref} variant="sub" label="Lab pages" />}
      </header>

      {inLab ? (
        <main className={styles.main} tabIndex={-1}>
          {!ownHeading && (
            <div className={styles.heading}>
              <h1 className={styles.h1}>{tab === "lab" ? "The Lab" : LAB_PAGES.find((t) => t.id === tab)?.label}</h1>
              {SUBTITLES[tab] && <p className={styles.subtitle}>{SUBTITLES[tab]}</p>}
            </div>
          )}
          {tab === "lab" && <LabOverview />}
          {tab === "gauntlet" && <Gauntlet />}
          {tab === "clocks" && <Clocks />}
          {tab === "locks" && <Locks />}
          {tab === "matchups" && <Matchups />}
          {tab === "championship" && <Championship />}
          {tab === "tiers" && <TierList />}
          {tab === "autobrew" && <AutoBrewer />}
          {tab === "doctor" && <Doctor />}
          {tab === "collection" && !mode.static && <Collection />}
          {tab === "wishlist" && !mode.static && <Wishlist />}
        </main>
      ) : (
        <main tabIndex={-1} className={deck ? a.mainDeck : a.main}>
          {deck ? <DeckPage key={deck} slug={deck} section={section} /> : tab === "decks" ? <Decks /> : <Home />}
        </main>
      )}

      {inLab ? (
        <footer className={styles.discipline}>
          <strong>Read shapes, not decimals.</strong> Clock curves are unblocked goldfish ceilings;
          disruption is availability, not effectiveness; the durability tiebreak and T_grind are
          judgment. Roster, clocks and scores are read from the knowledge base.{" "}
          {mode.static
            ? <>The simulations here were run ahead of time{mode.manifest?.generated && <>, on {mode.manifest.generated}</>}.</>
            : "The simulations run live."}
        </footer>
      ) : (
        <footer className={a.foot}>
          Kill turns and rulings come from this collection's own decklists and
          simulations. The owner's tools are in the <a href={tabHref("lab")}>Lab</a>.
        </footer>
      )}
    </>
  );
}
