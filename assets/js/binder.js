(function () {
  "use strict";

  function leafIdFromHash(hash) {
    return (hash || "").replace(/^#leaf-/, "");
  }

  function isInteractiveTarget(target) {
    return target instanceof Element && Boolean(target.closest(
      "a, button, input, select, textarea, summary, [contenteditable='true']"
    ));
  }

  function initBinder(root) {
    const leaves = Array.from(root.querySelectorAll("[data-binder-leaf]"));
    if (!leaves.length && !root.hasAttribute("data-home-exhibits")) return;

    const controls = root.querySelector("[data-binder-controls]");
    const previous = controls && controls.querySelector("[data-binder-prev]");
    const next = controls && controls.querySelector("[data-binder-next]");
    const position = controls && controls.querySelector("[data-binder-position]");
    const dialog = root.querySelector("[data-card-inspector]");
    const binderRoots = document.querySelectorAll("[data-binder]");
    const mobile = window.matchMedia("(max-width: 720px)");
    const leafIndex = new Map(leaves.map((leaf, index) => [leaf, index]));
    const idIndex = new Map(leaves.map((leaf, index) => [leaf.dataset.binderLeaf, index]));
    const pocketButtons = Array.from(root.querySelectorAll("[data-card-inspector-trigger]"));
    let index = indexFromHash(0);
    let originFocus = null;
    let inspectedIndex = -1;

    function indexFromHash(fallback) {
      return idIndex.get(leafIdFromHash(window.location.hash)) ?? fallback;
    }

    function ownsCurrentHash() {
      return idIndex.has(leafIdFromHash(window.location.hash));
    }

    function normalizedIndex(candidate) {
      const bounded = Math.max(0, Math.min(candidate, leaves.length - 1));
      return mobile.matches ? bounded : bounded - (bounded % 2);
    }

    function hashFor(leafIndex) {
      return "#leaf-" + leaves[leafIndex].dataset.binderLeaf;
    }

    function setHash(leafIndex, replace) {
      const hash = hashFor(leafIndex);
      if (window.location.hash === hash) return;
      if (replace) {
        window.history.replaceState(null, "", hash);
      } else {
        window.history.pushState(null, "", hash);
      }
    }

    function render(syncHash) {
      index = normalizedIndex(index);
      const activeIndexes = mobile.matches ? [index] : [index, index + 1];
      const activeLeaves = leaves.filter((_leaf, leafIndex) => activeIndexes.includes(leafIndex));
      leaves.forEach((leaf, leafIndex) => {
        leaf.classList.toggle("is-active", activeIndexes.includes(leafIndex));
      });
      root.querySelectorAll("[data-binder-spread]").forEach((spread) => {
        spread.classList.toggle("is-active", activeLeaves.some((leaf) => spread.contains(leaf)));
      });
      if (previous) previous.href = hashFor(normalizedIndex(index - (mobile.matches ? 1 : 2)));
      if (next) next.href = hashFor(normalizedIndex(index + (mobile.matches ? 1 : 2)));
      if (position) {
        const spread = Math.floor(index / 2) + 1;
        const spreads = Math.ceil(leaves.length / 2);
        position.textContent = mobile.matches
          ? "Leaf " + (index + 1) + " of " + leaves.length + " · spread " + spread + " of " + spreads
          : "Spread " + spread + " of " + spreads + " · leaves " + (index + 1)
            + (index + 1 < leaves.length ? "–" + (index + 2) : "");
      }
      root.dataset.binderReady = "true";
      if (syncHash) setHash(index, true);
    }

    function goTo(candidate) {
      index = normalizedIndex(candidate);
      setHash(index, false);
      render(false);
    }

    function move(direction) {
      goTo(index + direction * (mobile.matches ? 1 : 2));
    }

    if (previous) {
      previous.addEventListener("click", (event) => {
        event.preventDefault();
        move(-1);
      });
    }
    if (next) {
      next.addEventListener("click", (event) => {
        event.preventDefault();
        move(1);
      });
    }

    function renderHashDestination() {
      if (!ownsCurrentHash()) return;
      index = indexFromHash(index);
      render(false);
    }

    window.addEventListener("hashchange", renderHashDestination);
    window.addEventListener("popstate", renderHashDestination);
    const onMediaChange = () => {
      if (leaves.length) render((root.dataset.binder !== "waifu" && !window.location.hash) || ownsCurrentHash());
    };
    if (mobile.addEventListener) {
      mobile.addEventListener("change", onMediaChange);
    } else {
      mobile.addListener(onMediaChange);
    }

    document.addEventListener("keydown", (event) => {
      if (!leaves.length) return;
      const eventRoot = event.target instanceof Element && event.target.closest("[data-binder]");
      const belongsToRoot = eventRoot ? eventRoot === root : binderRoots.length === 1;
      if (!belongsToRoot || document.querySelector("dialog[open]")
          || event.defaultPrevented || isInteractiveTarget(event.target)) return;
      if (event.key === "ArrowLeft") {
        event.preventDefault();
        move(-1);
      } else if (event.key === "ArrowRight") {
        event.preventDefault();
        move(1);
      }
    });

    if (dialog) {
      const close = dialog.querySelector("[data-card-inspector-close]");
      const priorCard = dialog.querySelector("[data-card-inspector-previous]");
      const nextCard = dialog.querySelector("[data-card-inspector-next]");
      const enlarge = dialog.querySelector("[data-card-inspector-enlarge]");
      const image = dialog.querySelector("[data-card-inspector-image]");
      const stage = dialog.querySelector("[data-card-inspector-stage]");
      const imageError = dialog.querySelector("[data-card-inspector-error]");
      const inspectorPosition = dialog.querySelector("[data-card-inspector-position]");
      const name = dialog.querySelector("[data-card-inspector-name]");
      const printedName = dialog.querySelector("[data-card-inspector-printed-name]");
      const imageNote = dialog.querySelector("[data-card-inspector-image-note]");
      const sourceRecord = dialog.querySelector("[data-card-inspector-source-record]");
      const sourceSummary = sourceRecord && sourceRecord.querySelector("summary");
      const fields = new Map(Array.from(dialog.querySelectorAll("[data-card-inspector-field]"))
        .map((field) => [field.dataset.cardInspectorField, field]));
      const expectedFields = [
        "language",
        "set-number",
        "theme-pocket",
        "image-classification",
        "image-source",
        "image-note",
        "placement"
      ];

      function hasRequiredInspectorParts() {
        return Boolean(close && priorCard && nextCard && enlarge && image && stage && imageError
          && inspectorPosition && name && printedName && imageNote && sourceRecord && sourceSummary)
          && expectedFields.every((field) => fields.has(field));
      }

      function setField(field, value) {
        const target = fields.get(field);
        if (!target) return;
        target.textContent = value || "";
        target.hidden = !value;
      }

      function collectionLabel(button) {
        if (button.dataset.inspectorCollection) return button.dataset.inspectorCollection;
        return {
          "volume-1": "Volume I",
          "volume-2": "Volume II",
          "stamped-cards": "Stamped Cards",
          "emolga-masterset": "Emolga Masterset",
          waifu: "Trainer Full Arts",
          holding: "Holding"
        }[root.dataset.binder] || "Collection";
      }

      function locationText(button) {
        return button.dataset.inspectorLocation
          || [button.dataset.leafTheme, "pocket " + button.dataset.pocketPosition].join(" · ");
      }

      function placementText(button) {
        if (button.dataset.inspectorPlacement) return button.dataset.inspectorPlacement;
        if (button.dataset.cardIdentityConfidence && button.dataset.placementStatus === "pending") {
          return "PDF-order digital page";
        }
        if (button.dataset.placementStatus !== "pending") {
          return button.dataset.cardIdentityConfidence
            ? "Photographed pocket (placement observed)"
            : "Confirmed placement";
        }
        const detail = button.dataset.placementObservedCardId
          ? "observed " + button.dataset.placementObservedCardId
          : button.dataset.placementPhysicalState === "unknown"
            ? "physical state unknown"
            : "awaiting review";
        return "Placement pending confirmation · " + detail;
      }

      function classificationText(classification) {
        return {
          exact: "Exact image",
          "photo-crop": "Photo crop",
          proxy: root.dataset.binder === "emolga-masterset"
            ? "Catalog reference image"
            : "Reference image",
          missing: "Image unavailable"
        }[classification] || classification;
      }

      function languageText(language) {
        return {
          EN: "English",
          JP: "Japanese",
          ZH: "Simplified Chinese",
          CN: "Simplified Chinese"
        }[language] || language || "Not catalogued";
      }

      function imageNoteText(button) {
        if (button.dataset.classification === "photo-crop") {
          return "Photo crop · shown at its own resolution, not as a high-resolution scan.";
        }
        if (button.dataset.classification === "proxy") {
          return button.dataset.placeholderWanted
            ? "Reference image · wanted print, finish and ownership not verified."
            : "Reference image · not proof of the physical printing.";
        }
        if (button.dataset.classification === "missing") return "Image unavailable.";
        return "Exact image · shown no larger than its source.";
      }

      function publicSourceText(button) {
        const parts = ["The image is classified as " + classificationText(button.dataset.classification).toLowerCase() + "."];
        if (button.dataset.imageProvenance && button.dataset.imageProvenance !== "No source recorded") {
          parts.push("Image source: " + button.dataset.imageProvenance + ".");
        }
        const source = button.dataset.imageSource || "";
        if (/^https?:\/\//.test(source)) parts.push("Public source: " + source + ".");
        return parts.join(" ");
      }

      function fitImage() {
        dialog.classList.remove("is-enlarged");
        enlarge.setAttribute("aria-pressed", "false");
        enlarge.textContent = "Enlarge";
        stage.scrollTo(0, 0);
      }

      if (!hasRequiredInspectorParts()) return;

      function renderInspector(button) {
        const focusedAdjacentControl = [priorCard, nextCard, enlarge].includes(document.activeElement)
          ? document.activeElement
          : null;
        inspectedIndex = pocketButtons.indexOf(button);
        fitImage();
        name.textContent = button.dataset.cardPrintedName
          ? button.dataset.cardEnglishName || button.dataset.cardName || "Card"
          : button.dataset.cardName || button.dataset.cardEnglishName || "Card";
        printedName.textContent = button.dataset.cardPrintedName || "";
        if (button.dataset.cardPrintedName) {
          printedName.setAttribute("lang", button.dataset.cardLanguage === "JP" ? "ja" : "zh-Hans");
        } else {
          printedName.removeAttribute("lang");
        }
        const location = locationText(button);
        inspectorPosition.textContent = [collectionLabel(button), location].join(" · ");
        setField("language", languageText(button.dataset.cardLanguage));
        const setNumber = [button.dataset.cardSet, button.dataset.cardNumber]
          .filter((value) => value && value.trim())
          .join(" · ");
        setField("set-number", setNumber || "Unresolved");
        setField("theme-pocket", location);
        setField("image-classification", classificationText(button.dataset.classification));
        setField("image-source", publicSourceText(button));
        setField("image-note", button.dataset.imageNote ? "Review note: " + button.dataset.imageNote : "");
        setField("placement", placementText(button));
        if (button.dataset.sortStatus) {
          setField("sort-status", "Sort decision: " + button.dataset.sortStatus
            + (button.dataset.sortSubsection ? " · " + button.dataset.sortSubsection : "") + ".");
        } else {
          setField("sort-status", "");
        }
        if (button.dataset.identityConfidence) {
          setField("identity-confidence", "Identity confidence: " + button.dataset.identityConfidence + ".");
        } else if (button.dataset.cardIdentityNote) {
          setField("identity-confidence", "Identity note: " + button.dataset.cardIdentityNote + ".");
        } else {
          setField("identity-confidence", "");
        }
        const width = Number.parseInt(button.dataset.inspectorWidth, 10) || 0;
        const height = Number.parseInt(button.dataset.inspectorHeight, 10) || 0;
        image.dataset.naturalWidth = String(width);
        image.dataset.naturalHeight = String(height);
        image.style.setProperty("--card-natural-width", width + "px");
        image.style.setProperty("--card-natural-height", height + "px");
        image.removeAttribute("src");
        image.alt = [button.dataset.cardName, setNumber]
          .filter((value) => value && value.trim())
          .join(", ");
        image.hidden = !button.dataset.inspectorSrc;
        imageError.hidden = Boolean(button.dataset.inspectorSrc);
        if (button.dataset.inspectorSrc) image.src = button.dataset.inspectorSrc;
        imageNote.textContent = imageNoteText(button);
        priorCard.disabled = inspectedIndex <= 0;
        nextCard.disabled = inspectedIndex >= pocketButtons.length - 1;
        enlarge.disabled = !button.dataset.inspectorSrc || !width || !height;
        sourceRecord.open = false;
        if (focusedAdjacentControl && focusedAdjacentControl.disabled) close.focus();
      }

      function openInspector(button) {
        const destinationIndex = leafIndex.get(button.closest("[data-binder-leaf]"));
        if (destinationIndex !== undefined && !button.closest("[data-binder-leaf]").classList.contains("is-active")) {
          goTo(destinationIndex);
        }
        if (!dialog.open) originFocus = button;
        renderInspector(button);
        if (!dialog.open) {
          dialog.showModal();
          close.focus();
        }
      }

      function showAdjacent(change) {
        const adjacent = pocketButtons[inspectedIndex + change];
        if (adjacent) openInspector(adjacent);
      }

      pocketButtons.forEach((button) => {
        button.addEventListener("click", (event) => {
          event.preventDefault();
          openInspector(button);
        });
        if (root.hasAttribute("data-home-exhibits")) button.disabled = false;
      });
      if (root.hasAttribute("data-home-exhibits")) root.dataset.homeReady = "true";
      close.addEventListener("click", () => dialog.close());
      priorCard.addEventListener("click", () => showAdjacent(-1));
      nextCard.addEventListener("click", () => showAdjacent(1));
      enlarge.addEventListener("click", () => {
        const enlarged = dialog.classList.toggle("is-enlarged");
        enlarge.setAttribute("aria-pressed", String(enlarged));
        enlarge.textContent = enlarged ? "Fit card" : "Enlarge";
        if (enlarged) {
          stage.scrollLeft = Math.max(0, (stage.scrollWidth - stage.clientWidth) / 2);
          stage.scrollTop = Math.max(0, (stage.scrollHeight - stage.clientHeight) / 2);
          stage.focus();
        } else {
          stage.scrollTo(0, 0);
        }
      });
      image.addEventListener("error", () => {
        image.hidden = true;
        imageError.hidden = false;
        enlarge.disabled = true;
      });
      dialog.addEventListener("cancel", (event) => {
        event.preventDefault();
        dialog.close();
      });
      dialog.addEventListener("close", () => {
        image.removeAttribute("src");
        image.alt = "";
        image.hidden = true;
        imageError.hidden = true;
        fitImage();
        if (originFocus && originFocus.isConnected) {
          const originLeaf = originFocus.closest("[data-binder-leaf]");
          const originIndex = leafIndex.get(originLeaf);
          if (originIndex !== undefined && !originLeaf.classList.contains("is-active")) {
            index = normalizedIndex(originIndex);
            render(false);
            setHash(index, true);
          }
          originFocus.focus();
        }
        originFocus = null;
      });
      dialog.addEventListener("keydown", (event) => {
        if (event.key === "ArrowLeft" && !dialog.classList.contains("is-enlarged")
            && !priorCard.disabled) {
          event.preventDefault();
          showAdjacent(-1);
          return;
        }
        if (event.key === "ArrowRight" && !dialog.classList.contains("is-enlarged")
            && !nextCard.disabled) {
          event.preventDefault();
          showAdjacent(1);
          return;
        }
        if (event.key !== "Tab") return;
        const focusable = [close, stage, sourceSummary, priorCard, enlarge, nextCard]
          .filter((control) => control && !control.disabled && !control.hidden);
        const first = focusable[0];
        const last = focusable[focusable.length - 1];
        if (!first || !last) return;
        if (!focusable.includes(document.activeElement)) {
          event.preventDefault();
          (event.shiftKey ? last : first).focus();
        } else if (event.shiftKey && document.activeElement === first) {
          event.preventDefault();
          last.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
          event.preventDefault();
          first.focus();
        }
      });
    }

    if (leaves.length) {
      const syncInitialHash = (root.dataset.binder !== "waifu" && !window.location.hash)
        || ownsCurrentHash();
      render(syncInitialHash);
    }
  }

  window.initBinder = initBinder;
  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-binder], [data-home-exhibits]").forEach(initBinder);
  });
}());
