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
    const spreads = root.querySelector("[data-binder-spreads]");
    const dialog = root.querySelector("[data-card-inspector]");
    const binderRoots = document.querySelectorAll("[data-binder]");
    const mobile = window.matchMedia("(max-width: 720px)");
    const navigationLeaves = leaves.filter((leaf) => leaf.dataset.binderNavigation !== "skip");
    const leafIndex = new Map(navigationLeaves.map((leaf, index) => [leaf, index]));
    const leavesById = new Map(leaves.map((leaf) => [leaf.dataset.binderLeaf, leaf]));
    const pocketButtons = Array.from(root.querySelectorAll("[data-card-inspector-trigger]"));
    let index = indexFromHash(0);
    let originFocus = null;
    let inspectedIndex = -1;
    let pointerGesture = null;
    let suppressClickUntil = 0;

    function physicalLeafNumber(leaf) {
      return Number.parseInt(leaf && leaf.dataset.binderPhysicalLeaf, 10) || 0;
    }

    function navigationIndexForLeaf(leaf) {
      const direct = leafIndex.get(leaf);
      if (direct !== undefined) return direct;
      const sourceNumber = physicalLeafNumber(leaf);
      const following = navigationLeaves.findIndex((candidate) => physicalLeafNumber(candidate) > sourceNumber);
      return following === -1 ? Math.max(0, navigationLeaves.length - 1) : following;
    }

    function indexFromHash(fallback) {
      const leaf = leavesById.get(leafIdFromHash(window.location.hash));
      return leaf ? navigationIndexForLeaf(leaf) : fallback;
    }

    function ownsCurrentHash() {
      return leavesById.has(leafIdFromHash(window.location.hash));
    }

    function scrollToLegacyHashTarget() {
      if (ownsCurrentHash() || !window.location.hash || !document.getElementById) return false;
      const target = document.getElementById(window.location.hash.slice(1));
      if (!target || !target.classList.contains("holding-legacy-target") || !target.scrollIntoView) return false;
      target.scrollIntoView({ block: "start" });
      return true;
    }

    function normalizedIndex(candidate) {
      if (!navigationLeaves.length) return 0;
      const bounded = Math.max(0, Math.min(candidate, navigationLeaves.length - 1));
      return mobile.matches ? bounded : bounded - (bounded % 2);
    }

    function hashFor(leafIndex) {
      return "#leaf-" + navigationLeaves[leafIndex].dataset.binderLeaf;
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
      const activeLeaves = activeIndexes
        .filter((activeIndex) => activeIndex < navigationLeaves.length)
        .map((activeIndex) => navigationLeaves[activeIndex]);
      leaves.forEach((leaf) => leaf.classList.toggle("is-active", activeLeaves.includes(leaf)));
      root.querySelectorAll("[data-binder-spread]").forEach((spread) => {
        spread.classList.toggle("is-active", activeLeaves.some((leaf) => spread.contains(leaf)));
      });
      if (previous) previous.href = hashFor(normalizedIndex(index - (mobile.matches ? 1 : 2)));
      if (next) next.href = hashFor(normalizedIndex(index + (mobile.matches ? 1 : 2)));
      if (position) {
        const spread = Math.floor(index / 2) + 1;
        const spreadCount = Math.ceil(navigationLeaves.length / 2);
        const chapterLabels = Array.from(new Set(activeLeaves
          .map((leaf) => leaf.dataset.binderChapter)
          .filter(Boolean)));
        const chapter = chapterLabels.join(" / ");
        const spreadPosition = "spread " + spread + " of " + spreadCount;
        const mobileLeaf = mobile.matches
          ? " · leaf " + (index + 1) + " of " + navigationLeaves.length
          : "";
        position.textContent = chapter
          ? chapter + " · " + spreadPosition + mobileLeaf
          : "Binder · " + spreadPosition + mobileLeaf;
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
      if (!ownsCurrentHash()) {
        scrollToLegacyHashTarget();
        return;
      }
      const destination = leavesById.get(leafIdFromHash(window.location.hash));
      index = navigationIndexForLeaf(destination);
      if (destination && leafIndex.get(destination) === undefined) setHash(index, true);
      render(false);
    }

    if (spreads) {
      spreads.addEventListener("pointerdown", (event) => {
        if (!mobile.matches || !event.isPrimary || pointerGesture
            || !["touch", "pen"].includes(event.pointerType)) return;
        pointerGesture = {
          id: event.pointerId,
          x: event.clientX,
          y: event.clientY,
        };
      });
      spreads.addEventListener("pointerup", (event) => {
        if (!pointerGesture || event.pointerId !== pointerGesture.id) return;
        const xDistance = event.clientX - pointerGesture.x;
        const yDistance = event.clientY - pointerGesture.y;
        pointerGesture = null;
        if (Math.abs(xDistance) < 56 || Math.abs(xDistance) <= Math.abs(yDistance) * 1.25) return;
        suppressClickUntil = Date.now() + 400;
        event.preventDefault();
        move(xDistance < 0 ? 1 : -1);
      });
      spreads.addEventListener("pointercancel", (event) => {
        if (pointerGesture && event.pointerId === pointerGesture.id) pointerGesture = null;
      });
    }

    root.addEventListener("click", (event) => {
      if (Date.now() > suppressClickUntil) return;
      suppressClickUntil = 0;
      event.preventDefault();
      event.stopPropagation();
    }, true);

    window.addEventListener("hashchange", renderHashDestination);
    window.addEventListener("popstate", renderHashDestination);
    const onMediaChange = () => {
      if (!leaves.length) return;
      if (ownsCurrentHash()) {
        index = navigationIndexForLeaf(leavesById.get(leafIdFromHash(window.location.hash)));
      }
      render(false);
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
        if (target.parentElement && target.parentElement.tagName === "DIV") {
          target.parentElement.hidden = !value;
        }
      }

      function collectionLabel(button) {
        if (button.dataset.inspectorCollection) return button.dataset.inspectorCollection;
        return {
          "volume-1": "Volume I",
          "volume-2": "Volume II",
          "stamped-cards": "Stamped Cards",
          "emolga-masterset": "Emolga Masterset",
          "pikachu-30th": "Pikachu 30th Anniversary",
          empoleon: "Empoleon",
          waifu: "Trainer Full Arts",
          keepers: "Keepers",
          holding: "Holding"
        }[root.dataset.binder] || "Collection";
      }

      function locationText(button) {
        return button.dataset.inspectorLocation
          || [button.dataset.leafTheme, "pocket " + button.dataset.pocketPosition].join(" · ");
      }

      function placementText(button) {
        if (button.dataset.inspectorPlacement) return button.dataset.inspectorPlacement;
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
        if (language === "N/A") return "";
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
          if (button.dataset.placeholderWanted === "025/BW-P") return "Placeholder, never released · not owned.";
          return button.dataset.placeholderWanted
            ? "Reference image · wanted print, not owned; finish unverified."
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
        const customPiece = ["empoleon-08", "elesa-01", "elesa-02", "elesa-03"].includes(button.dataset.cardId);
        const setNumber = [button.dataset.cardSet, button.dataset.cardNumber]
          .filter((value) => value && value.trim())
          .join(" · ");
        setField("set-number", customPiece ? "Custom piece, not an official card" : setNumber || "Unresolved");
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
        } else if (!customPiece && button.dataset.cardConfidence === "uncertain") {
          setField("identity-confidence", "Printing not yet confirmed in hand.");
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
      render(false);
      scrollToLegacyHashTarget();
    }
  }

  window.initBinder = initBinder;
  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-binder], [data-home-exhibits]").forEach(initBinder);
  });
}());
