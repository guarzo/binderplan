import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const rootDir = path.resolve(__dirname, "..");
const binderScript = fs.readFileSync(path.join(rootDir, "assets/js/binder.js"), "utf8");

function datasetKey(attribute) {
  return attribute.slice(5).replace(/-([a-z])/g, (_, letter) => letter.toUpperCase());
}

class FakeClassList {
  constructor() {
    this.classes = new Set();
  }

  toggle(name, force) {
    const enabled = force === undefined ? !this.classes.has(name) : force;
    if (enabled) this.classes.add(name);
    else this.classes.delete(name);
    return enabled;
  }

  add(name) { this.classes.add(name); }
  remove(name) { this.classes.delete(name); }

  contains(name) {
    return this.classes.has(name);
  }
}

class FakeElement {
  constructor(tagName, attributes = {}) {
    this.tagName = tagName.toUpperCase();
    this.children = [];
    this.parentElement = null;
    this.attributes = new Map();
    this.dataset = {};
    this.classList = new FakeClassList();
    this.style = {
      values: new Map(),
      setProperty(name, value) { this.values.set(name, value); },
    };
    this.listeners = new Map();
    this.textContent = "";
    this.href = "";

    Object.entries(attributes).forEach(([name, value]) => {
      this.setAttribute(name, value);
    });
  }

  append(...children) {
    children.forEach((child) => {
      child.parentElement = this;
      this.children.push(child);
    });
  }

  get textContent() {
    return this._textContent + this.children.map((child) => child.textContent).join("");
  }

  set textContent(value) {
    this._textContent = String(value);
    this.children = [];
  }

  setAttribute(name, value = "") {
    const stringValue = String(value);
    this.attributes.set(name, stringValue);
    if (name.startsWith("data-")) this.dataset[datasetKey(name)] = stringValue;
    if (name === "href") this.href = stringValue;
  }

  getAttribute(name) {
    return this.attributes.has(name) ? this.attributes.get(name) : null;
  }

  hasAttribute(name) {
    return this.attributes.has(name);
  }

  removeAttribute(name) {
    this.attributes.delete(name);
    if (name.startsWith("data-")) delete this.dataset[datasetKey(name)];
  }

  addEventListener(type, listener) {
    if (!this.listeners.has(type)) this.listeners.set(type, []);
    this.listeners.get(type).push(listener);
  }

  dispatchEvent(event) {
    event.target ??= this;
    event.preventDefault ??= () => {};
    for (const listener of this.listeners.get(event.type) || []) listener(event);
  }

  querySelector(selector) {
    return this.querySelectorAll(selector)[0] || null;
  }

  querySelectorAll(selector) {
    const matches = [];
    const visit = (element) => {
      if (element.matches(selector)) matches.push(element);
      element.children.forEach(visit);
    };
    this.children.forEach(visit);
    return matches;
  }

  closest(selector) {
    for (let element = this; element; element = element.parentElement) {
      if (element.matches(selector)) return element;
    }
    return null;
  }

  contains(candidate) {
    if (candidate === this) return true;
    return this.children.some((child) => child.contains(candidate));
  }

  matches(selector) {
    return selector.split(",").some((part) => this.matchesSingle(part.trim()));
  }

  matchesSingle(selector) {
    if (!selector) return false;
    if (/^[a-z]+$/i.test(selector)) return this.tagName.toLowerCase() === selector.toLowerCase();

    const tagAndAttribute = selector.match(/^([a-z]+)?\[([^=\]]+)(?:=['\"]?([^'\"]+)['\"]?)?\]$/i);
    if (!tagAndAttribute) return false;

    const [, tagName, attribute, expectedValue] = tagAndAttribute;
    if (tagName && this.tagName.toLowerCase() !== tagName.toLowerCase()) return false;
    if (!this.hasAttribute(attribute)) return false;
    return expectedValue === undefined || this.getAttribute(attribute) === expectedValue;
  }
}

class FakeDocument extends FakeElement {
  constructor() {
    super("document");
  }
  createElement(tagName) { return new FakeElement(tagName); }
}

function keyboardEvent(key, target) {
  return {
    type: "keydown",
    key,
    target,
    defaultPrevented: false,
    preventDefault() {
      this.defaultPrevented = true;
    },
  };
}

function buildBinder(binderId = "volume-1") {
  const document = new FakeDocument();
  const root = new FakeElement("div", { "data-binder": binderId });
  const controls = new FakeElement("nav", { "data-binder-controls": "" });
  const previous = new FakeElement("a", { "data-binder-prev": "", href: "#leaf-v1-01" });
  const position = new FakeElement("p", { "data-binder-position": "", "aria-live": "polite" });
  const next = new FakeElement("a", { "data-binder-next": "", href: "#leaf-v1-03" });
  const spreads = new FakeElement("div", { "data-binder-spreads": "" });

  controls.append(previous, position, next);
  for (let spreadIndex = 0; spreadIndex < 2; spreadIndex += 1) {
    const spread = new FakeElement("div", { "data-binder-spread": String(spreadIndex + 1) });
    for (let leafOffset = 0; leafOffset < 2; leafOffset += 1) {
      const leafNumber = spreadIndex * 2 + leafOffset + 1;
      const leaf = new FakeElement("section", {
        id: `leaf-v1-0${leafNumber}`,
        "data-binder-leaf": `v1-0${leafNumber}`,
      });
      spread.append(leaf);
    }
    spreads.append(spread);
  }
  root.append(controls, spreads);
  document.append(root);
  return { document, root, previous, position, next };
}

function runScenario({ mobile, directHash, directEvent, binderId, initialHash = "", breakpointChange = false }) {
  const { document, root, previous, position, next } = buildBinder(binderId);
  const location = { hash: initialHash };
  let onMediaChange;
  const mediaQuery = {
    matches: mobile,
    addEventListener(type, listener) { if (type === "change") onMediaChange = listener; },
    addListener(listener) { onMediaChange = listener; },
  };
  const windowListeners = new Map();
  const window = {
    location,
    history: {
      pushState(_state, _title, hash) { location.hash = hash; },
      replaceState(_state, _title, hash) { location.hash = hash; },
    },
    matchMedia() { return mediaQuery; },
    addEventListener(type, listener) {
      if (!windowListeners.has(type)) windowListeners.set(type, []);
      windowListeners.get(type).push(listener);
    },
    dispatchEvent(event) {
      event.target ??= this;
      for (const listener of windowListeners.get(event.type) || []) listener(event);
    },
  };

  const context = vm.createContext({
    window,
    document,
    Element: FakeElement,
    console,
  });
  vm.runInContext(binderScript, context, { filename: "assets/js/binder.js" });
  document.dispatchEvent({ type: "DOMContentLoaded", target: document });

  const snapshot = () => ({
    status: position.textContent,
    hash: location.hash,
    previousHref: previous.href,
    nextHref: next.href,
  });

  const initial = snapshot();
  let afterBreakpoint;
  if (breakpointChange) {
    mediaQuery.matches = !mobile;
    onMediaChange();
    afterBreakpoint = snapshot();
    mediaQuery.matches = mobile;
    onMediaChange();
  }
  const right = keyboardEvent("ArrowRight", root);
  document.dispatchEvent(right);
  const afterRight = snapshot();
  const left = keyboardEvent("ArrowLeft", root);
  document.dispatchEvent(left);
  const afterLeft = snapshot();
  location.hash = directHash;
  window.dispatchEvent({ type: directEvent, target: window });
  const afterLocationEvent = snapshot();

  assert.equal(right.defaultPrevented, true, "ArrowRight should be handled");
  assert.equal(left.defaultPrevented, true, "ArrowLeft should be handled");
  assert.notEqual(initial.status, "", "bootstrap should populate initial live status");
  assert.notEqual(afterRight.status, "", "navigated live status should be nonempty");
  assert.notEqual(afterLocationEvent.status, "", "location event status should be nonempty");

  return { initial, afterBreakpoint, afterRight, afterLeft, afterLocationEvent };
}

const desktop = runScenario({ mobile: false, directHash: "#leaf-v1-03", directEvent: "hashchange" });
assert.deepEqual(desktop.initial, {
  status: "Spread 1 of 2 · leaves 1–2",
  hash: "#leaf-v1-01",
  previousHref: "#leaf-v1-01",
  nextHref: "#leaf-v1-03",
});
assert.deepEqual(desktop.afterRight, {
  status: "Spread 2 of 2 · leaves 3–4",
  hash: "#leaf-v1-03",
  previousHref: "#leaf-v1-01",
  nextHref: "#leaf-v1-03",
});
assert.deepEqual(desktop.afterLeft, desktop.initial);
assert.deepEqual(desktop.afterLocationEvent, desktop.afterRight);

// A non-leaf anchor on the same page (such as Holding's Trade section) must survive
// binder initialization; otherwise direct links to that section are unusable.
const section = runScenario({ mobile: false, initialHash: "#trade-cards", directHash: "#leaf-v1-03", directEvent: "hashchange" });
assert.equal(section.initial.hash, "#trade-cards");
assert.equal(section.afterLocationEvent.hash, "#leaf-v1-03");

const mobile = runScenario({ mobile: true, directHash: "#leaf-v1-04", directEvent: "popstate" });
assert.deepEqual(mobile.initial, {
  status: "Leaf 1 of 4 · spread 1 of 2",
  hash: "#leaf-v1-01",
  previousHref: "#leaf-v1-01",
  nextHref: "#leaf-v1-02",
});
assert.deepEqual(mobile.afterRight, {
  status: "Leaf 2 of 4 · spread 1 of 2",
  hash: "#leaf-v1-02",
  previousHref: "#leaf-v1-01",
  nextHref: "#leaf-v1-03",
});
assert.deepEqual(mobile.afterLeft, mobile.initial);
assert.deepEqual(mobile.afterLocationEvent, {
  status: "Leaf 4 of 4 · spread 2 of 2",
  hash: "#leaf-v1-04",
  previousHref: "#leaf-v1-03",
  nextHref: "#leaf-v1-04",
});

const trainer = runScenario({ mobile: true, binderId: "waifu", directHash: "#leaf-v1-04", directEvent: "hashchange", breakpointChange: true });
assert.equal(trainer.initial.hash, "", "Trainer gallery opens at its introduction, not below the sticky header");
assert.equal(trainer.afterBreakpoint.hash, "", "Breakpoint changes must not add a hash to the Trainer gallery");
assert.equal(trainer.afterRight.hash, "#leaf-v1-02", "Trainer page navigation still updates the leaf hash");
assert.equal(trainer.afterLocationEvent.hash, "#leaf-v1-04", "Trainer deep links remain navigable");

// The homepage wall uses the same inspector details without adding binder leaves.
{
  const document = new FakeDocument();
  const wall = new FakeElement("section", { "data-home-exhibits": "", "data-binder": "emolga-masterset" });
  const cards = ["Sandshrew", "Audino · タブンネ"].map((cardName) => new FakeElement("button", {
    "data-card-id": cardName,
    "data-card-inspector-trigger": "",
    "data-card-name": cardName,
    "data-card-english-name": cardName.split(" · ")[0],
    "data-card-printed-name": cardName.includes(" · ") ? "タブンネ" : "",
    "data-card-language": "JP",
    "data-card-set": "sv11B",
    "data-card-number": "156/086",
    "data-leaf-theme": "Calm in Nature",
    "data-pocket-position": "1",
    "data-classification": "exact",
    "data-image-provenance": "Reviewed image",
    "data-image-source": "docs/evidence/private/card.webp",
    "data-placement-status": "confirmed",
    "data-sort-status": "Keeper", "data-sort-subsection": "Heritage",
    "data-identity-confidence": "medium",
    "data-inspector-collection": "Volume II",
    "data-inspector-src": "/images/test.webp",
    "data-inspector-width": "299",
    "data-inspector-height": "418",
  }));
  cards[0].setAttribute("data-card-name", "Dark Emolga");
  const dialog = new FakeElement("dialog", { "data-card-inspector": "" });
  const close = new FakeElement("button", { "data-card-inspector-close": "" });
  const previous = new FakeElement("button", { "data-card-inspector-previous": "" });
  const next = new FakeElement("button", { "data-card-inspector-next": "" });
  const enlarge = new FakeElement("button", { "data-card-inspector-enlarge": "", "aria-pressed": "false" });
  const image = new FakeElement("img", { "data-card-inspector-image": "" });
  const stage = new FakeElement("div", { "data-card-inspector-stage": "", tabindex: "0" });
  const imageError = new FakeElement("p", { "data-card-inspector-error": "", hidden: "" });
  const imageNote = new FakeElement("figcaption", { "data-card-inspector-image-note": "" });
  const position = new FakeElement("p", { "data-card-inspector-position": "" });
  const name = new FakeElement("h2", { "data-card-inspector-name": "" });
  const printedName = new FakeElement("p", { "data-card-inspector-printed-name": "" });
  const sourceRecord = new FakeElement("div", { "data-card-inspector-source-record": "" });
  const sourceSummary = new FakeElement("summary");
  const fields = ["language", "set-number", "theme-pocket", "image-classification", "image-source", "image-note", "placement", "sort-status", "identity-confidence"]
    .map((field) => new FakeElement("dd", { "data-card-inspector-field": field }));
  dialog.showModal = () => { dialog.open = true; };
  dialog.close = () => { dialog.open = false; dialog.dispatchEvent({ type: "close" }); };
  image.removeAttribute = (attribute) => image.attributes.delete(attribute);
  stage.scrollTo = () => {};
  [close, previous, enlarge, next, stage, sourceSummary, ...cards].forEach((element) => {
    element.focus = () => { document.activeElement = element; };
    element.isConnected = true;
  });
  sourceRecord.append(sourceSummary);
  stage.append(image, imageError);
  dialog.append(position, close, previous, enlarge, next, stage, imageNote, name, printedName, sourceRecord, ...fields);
  wall.append(...cards, dialog);
  document.append(wall);
  const window = { location: { hash: "" }, matchMedia() { return { matches: false, addEventListener() {} }; }, addEventListener() {} };
  vm.runInContext(binderScript, vm.createContext({ window, document, Element: FakeElement, console }));
  document.dispatchEvent({ type: "DOMContentLoaded" });
  assert.equal(cards[0].disabled, false, "the wall frames are enabled when inspector JS is ready");
  cards[0].dispatchEvent({ type: "click" });
  assert.equal(dialog.open, true, "a frame opens the shared inspector");
  assert.equal(name.textContent, "Dark Emolga");
  assert.equal(position.textContent, "Volume II · Calm in Nature · pocket 1");
  assert.equal(image.dataset.naturalWidth, "299");
  assert.equal(image.dataset.naturalHeight, "418");
  assert.equal(imageNote.textContent, "Exact image · shown no larger than its source.");
  assert.match(fields.find((field) => field.dataset.cardInspectorField === "image-source").textContent, /^The image is classified as exact image\./);
  assert.doesNotMatch(fields.find((field) => field.dataset.cardInspectorField === "image-source").textContent, /docs\//);
  assert.equal(fields.find((field) => field.dataset.cardInspectorField === "sort-status").textContent, "Sort decision: Keeper · Heritage.");
  assert.equal(fields.find((field) => field.dataset.cardInspectorField === "identity-confidence").textContent, "Identity confidence: medium.");
  assert.equal(document.activeElement, close);
  next.dispatchEvent({ type: "click" });
  assert.equal(name.textContent, "Audino");
  assert.equal(printedName.textContent, "タブンネ");
  assert.equal(printedName.getAttribute("lang"), "ja");
  previous.dispatchEvent({ type: "click" });
  assert.equal(name.textContent, "Dark Emolga", "English card names preserve printing-specific identity");
  assert.equal(printedName.textContent, "", "switching to an English card clears the printed name");
  enlarge.dispatchEvent({ type: "click" });
  assert.equal(dialog.classList.contains("is-enlarged"), true);
  assert.equal(enlarge.getAttribute("aria-pressed"), "true");
  document.activeElement = close;
  const backwardsTab = keyboardEvent("Tab", close);
  backwardsTab.shiftKey = true;
  dialog.dispatchEvent(backwardsTab);
  assert.equal(document.activeElement, next, "Shift+Tab wraps to the final enabled dialog action");
  close.dispatchEvent({ type: "click" });
  assert.equal(document.activeElement, cards[0], "closing returns focus to the opening frame");
  cards[0].setAttribute("data-classification", "proxy");
  cards[0].setAttribute("data-ownership", "owned");
  cards[0].dispatchEvent({ type: "click" });
  assert.equal(imageNote.textContent, "Reference image · not proof of the physical printing.",
    "owned Emolga cards are not described as wanted");
  cards[0].setAttribute("data-placeholder-wanted", "025/BW-P");
  cards[0].dispatchEvent({ type: "click" });
  assert.equal(imageNote.textContent, "Reference image · wanted print, not owned; finish unverified.",
    "wanted Emolga references state that the card is not owned");
}
