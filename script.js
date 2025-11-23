// 1. LOAD JSON DATA
// --------------------------------------------------------------------

let allSentences = [];
let currentSentenceIndex = 0;

// --------------------------------------------------------------------
// 2. HELPER FUNCTIONS TO WALK THE UD STRUCTURE
// --------------------------------------------------------------------

function findRoot(tokens) {
  return tokens.find(t => t.head === 0 && t.deprel === "root");
}

function findSubjectsOf(verbId, tokens) {
  return tokens.filter(t => t.head === verbId && t.deprel === "nsubj");
}

function findObjectsOf(verbId, tokens) {
  return tokens.filter(t => t.head === verbId && (t.deprel === "obj" || t.deprel === "iobj"));
}

function findAdvclHeads(tokens) {
  // subordinate clause verbs with deprel starting with "advcl"
  return tokens.filter(t => t.deprel.startsWith("advcl"));
}

function collectSubtree(headId, tokens) {
  // recursively collect a head and all its descendants
  const result = new Set([headId]);
  let changed = true;
  while (changed) {
    changed = false;
    for (const tok of tokens) {
      if (!result.has(tok.id) && result.has(tok.head)) {
        result.add(tok.id);
        changed = true;
      }
    }
  }
  return Array.from(result);
}

// --------------------------------------------------------------------
// 3. BUILD STAGED EXPLANATION STEPS FROM UD
// --------------------------------------------------------------------

// Helper to format morphological features
function formatMorph(token) {
  const m = token.morph || {};
  const parts = [];

  // For nouns
  if (token.upos === "NOUN" || token.upos === "PROPN") {
    if (m.case) parts.push(m.case === "nom" ? "nominative" : m.case === "acc" ? "accusative" : m.case === "gen" ? "genitive" : m.case === "dat" ? "dative" : m.case === "abl" ? "ablative" : m.case);
    if (m.number) parts.push(m.number === "sg" ? "singular" : m.number === "pl" ? "plural" : m.number);
    if (m.gender) parts.push(m.gender === "fem" ? "feminine" : m.gender === "masc" ? "masculine" : m.gender === "neut" ? "neuter" : m.gender);
  }

  // For adjectives
  if (token.upos === "ADJ") {
    if (m.case) parts.push(m.case === "nom" ? "nominative" : m.case === "acc" ? "accusative" : m.case === "gen" ? "genitive" : m.case === "dat" ? "dative" : m.case === "abl" ? "ablative" : m.case);
    if (m.number) parts.push(m.number === "sg" ? "singular" : m.number === "pl" ? "plural" : m.number);
    if (m.gender) parts.push(m.gender === "fem" ? "feminine" : m.gender === "masc" ? "masculine" : m.gender === "neut" ? "neuter" : m.gender);
  }

  // For verbs
  if (token.upos === "VERB" || token.upos === "AUX") {
    if (m.verbForm === "inf") {
      if (m.tense) parts.push(m.tense === "pres" ? "present" : m.tense === "perf" ? "perfect" : m.tense);
      if (m.voice) parts.push(m.voice === "act" ? "active" : m.voice === "pass" ? "passive" : m.voice);
      parts.push("infinitive");
    } else {
      if (m.tense) parts.push(m.tense === "pres" ? "present" : m.tense === "perf" ? "perfect" : m.tense === "imperf" ? "imperfect" : m.tense);
      if (m.mood) parts.push(m.mood === "ind" ? "indicative" : m.mood === "subj" ? "subjunctive" : m.mood === "imp" ? "imperative" : m.mood);
      if (m.voice) parts.push(m.voice === "act" ? "active" : m.voice === "pass" ? "passive" : m.voice);
      if (m.person) parts.push(`${m.person}rd person`);
      if (m.number) parts.push(m.number === "sg" ? "singular" : m.number === "pl" ? "plural" : m.number);
    }
  }

  return parts.join(" ");
}

// Helper to convert UPOS to readable English
function formatUPOS(upos) {
  const uposMap = {
    'NOUN': 'noun',
    'PROPN': 'proper noun',
    'VERB': 'verb',
    'ADJ': 'adjective',
    'ADV': 'adverb',
    'PRON': 'pronoun',
    'DET': 'determiner',
    'ADP': 'preposition',
    'CONJ': 'conjunction',
    'CCONJ': 'coordinating conjunction',
    'SCONJ': 'subordinating conjunction',
    'AUX': 'auxiliary verb',
    'PART': 'particle',
    'INTJ': 'interjection',
    'NUM': 'numeral',
    'PUNCT': 'punctuation',
    'X': 'other'
  };
  return uposMap[upos] || upos.toLowerCase();
}

// Helper to convert deprel to readable English
function formatDeprel(deprel) {
  const deprelMap = {
    'root': 'the main verb (root) of the sentence',
    'nsubj': 'the subject',
    'obj': 'the direct object',
    'iobj': 'the indirect object',
    'obl': 'an oblique nominal',
    'amod': 'an adjectival modifier',
    'advmod': 'an adverbial modifier',
    'det': 'a determiner',
    'case': 'a case marker (preposition)',
    'mark': 'a subordinating marker',
    'cc': 'a coordinating conjunction',
    'conj': 'a conjunct',
    'cop': 'a copula (linking verb)',
    'nmod': 'a nominal modifier',
    'acl': 'an adjectival clause',
    'advcl': 'an adverbial clause',
    'xcomp': 'an open clausal complement',
    'ccomp': 'a clausal complement',
    'vocative': 'a vocative',
    'discourse': 'a discourse element',
    'aux': 'an auxiliary verb'
  };

  // Handle complex deprels like "advcl:causal"
  const base = deprel.split(':')[0];
  return deprelMap[deprel] || deprelMap[base] || deprel;
}

function buildStepsFromUD(sentence) {
  const tokens = sentence.tokens;
  const root = findRoot(tokens);
  const advclHeads = findAdvclHeads(tokens);
  const allIds = tokens.map(t => t.id);

  const steps = [];

  // Step 1: Overview
  steps.push({
    label: "overview",
    highlight: allIds,
    caption: `The sentence is "${sentence.text}"`
  });

  // Identify main clause tokens and subordinate clause tokens
  const mainClauseIds = [];
  const subClauseIds = [];

  for (const tok of tokens) {
    let isInSubClause = false;
    for (const advHead of advclHeads) {
      const subtree = collectSubtree(advHead.id, tokens);
      if (subtree.includes(tok.id)) {
        isInSubClause = true;
        subClauseIds.push(tok.id);
        break;
      }
    }
    if (!isInSubClause) {
      mainClauseIds.push(tok.id);
    }
  }

  // Main clause overview
  const mainClauseWords = tokens.filter(t => mainClauseIds.includes(t.id)).map(t => t.form).join(" ");
  steps.push({
    label: "main-clause-overview",
    highlight: mainClauseIds,
    caption: `Main clause: "${mainClauseWords}". Let's examine each word.`
  });

  // Explain each word in the main clause
  for (const tok of tokens) {
    if (!mainClauseIds.includes(tok.id)) continue;

    // Skip punctuation
    if (tok.upos === "PUNCT") continue;

    const headToken = tok.head > 0 ? tokens.find(t => t.id === tok.head) : null;
    const morphDesc = formatMorph(tok);
    const uposReadable = formatUPOS(tok.upos);
    const deprelReadable = formatDeprel(tok.deprel);

    let caption = `"${tok.form.replace(/[,.]$/, "")}" is a ${uposReadable}`;
    if (morphDesc) caption += ` (${morphDesc})`;
    caption += `. `;

    // Explain dependency relation
    if (headToken) {
      caption += `It functions as ${deprelReadable} of "${headToken.form.replace(/[,.]$/, "")}".`;
    } else {
      caption += `It is ${deprelReadable}.`;
    }

    steps.push({
      label: `word-${tok.id}`,
      highlight: [tok.id],
      caption
    });
  }

  // Subordinate clause(s)
  for (const advHead of advclHeads) {
    const subtree = collectSubtree(advHead.id, tokens);
    const clauseTokens = tokens.filter(t => subtree.includes(t.id));
    const clauseWords = clauseTokens.map(t => t.form).join(" ");

    steps.push({
      label: "subordinate-clause-overview",
      highlight: subtree,
      caption: `Subordinate clause: "${clauseWords}". This clause functions as ${advHead.deprel}. Let's examine each word.`
    });

    // Explain each word in the subordinate clause
    for (const tok of clauseTokens) {
      // Skip punctuation
      if (tok.upos === "PUNCT") continue;

      const headToken = tok.head > 0 ? tokens.find(t => t.id === tok.head) : null;
      const morphDesc = formatMorph(tok);
      const uposReadable = formatUPOS(tok.upos);
      const deprelReadable = formatDeprel(tok.deprel);

      let caption = `"${tok.form.replace(/[,.]$/, "")}" is a ${uposReadable}`;
      if (morphDesc) caption += ` (${morphDesc})`;
      caption += `. `;

      // Explain dependency relation
      if (headToken) {
        caption += `It functions as ${deprelReadable} of "${headToken.form.replace(/[,.]$/, "")}".`;
      } else {
        caption += `It is ${deprelReadable}.`;
      }

      steps.push({
        label: `word-${tok.id}`,
        highlight: [tok.id],
        caption
      });
    }
  }

  return steps;
}

// --------------------------------------------------------------------
// 4. RENDERING + ANIMATION LOGIC
// --------------------------------------------------------------------

const sentenceEl = document.getElementById("sentence");
const captionEl = document.getElementById("caption");
const prevBtn = document.getElementById("prevBtn");
const nextBtn = document.getElementById("nextBtn");
const stepIndicatorEl = document.getElementById("stepIndicator");
const prevSentenceBtn = document.getElementById("prevSentenceBtn");
const nextSentenceBtn = document.getElementById("nextSentenceBtn");
const sentenceIndicatorEl = document.getElementById("sentenceIndicator");

let currentStepIndex = 0;
let steps = [];

function renderSentence(sentenceData) {
  // Clear previous content
  sentenceEl.innerHTML = "";

  // Render each token as a span with data-token-id
  sentenceData.tokens.forEach((tok, idx) => {
    const span = document.createElement("span");
    span.textContent = tok.form;
    span.className = "latin-word";
    span.dataset.tokenId = String(tok.id);

    // Mark punctuation so we don't dim/highlight it
    if (tok.upos === "PUNCT") {
      span.dataset.isPunct = "true";
    }

    sentenceEl.appendChild(span);

    // Add space after word, but not before punctuation
    const nextTok = sentenceData.tokens[idx + 1];
    if (tok.upos === "PUNCT") {
      sentenceEl.appendChild(document.createTextNode(" "));
    } else if (!nextTok || nextTok.upos !== "PUNCT") {
      sentenceEl.appendChild(document.createTextNode(" "));
    }
  });

  // Build steps for this sentence
  steps = buildStepsFromUD(sentenceData);
  currentStepIndex = 0;

  // Update sentence indicator
  sentenceIndicatorEl.textContent = `Sentence ${currentSentenceIndex + 1} of ${allSentences.length}`;
  prevSentenceBtn.disabled = currentSentenceIndex === 0;
  nextSentenceBtn.disabled = currentSentenceIndex === allSentences.length - 1;

  // Apply first step
  applyStep(currentStepIndex);
}

function applyStep(index) {
  const step = steps[index];
  const allWordEls = sentenceEl.querySelectorAll(".latin-word");

  allWordEls.forEach(el => {
    // Skip punctuation - don't highlight or dim
    if (el.dataset.isPunct === "true") {
      return;
    }

    const id = Number(el.dataset.tokenId);
    if (step.highlight.includes(id)) {
      el.classList.add("highlighted");
      el.classList.remove("dimmed");
    } else {
      el.classList.remove("highlighted");
      el.classList.add("dimmed");
    }
  });

  captionEl.textContent = step.caption;
  stepIndicatorEl.textContent = `Step ${index + 1} of ${steps.length}`;

  prevBtn.disabled = index === 0;
  nextBtn.disabled = index === steps.length - 1;
}

// Step navigation
prevBtn.addEventListener("click", () => {
  if (currentStepIndex > 0) {
    currentStepIndex--;
    applyStep(currentStepIndex);
  }
});

nextBtn.addEventListener("click", () => {
  if (currentStepIndex < steps.length - 1) {
    currentStepIndex++;
    applyStep(currentStepIndex);
  }
});

// Sentence navigation
prevSentenceBtn.addEventListener("click", () => {
  if (currentSentenceIndex > 0) {
    currentSentenceIndex--;
    renderSentence(allSentences[currentSentenceIndex]);
  }
});

nextSentenceBtn.addEventListener("click", () => {
  if (currentSentenceIndex < allSentences.length - 1) {
    currentSentenceIndex++;
    renderSentence(allSentences[currentSentenceIndex]);
  }
});

// --------------------------------------------------------------------
// 5. READER MODE & POPUP
// --------------------------------------------------------------------

const fullTextEl = document.getElementById("fullText");
const glossesListEl = document.getElementById("glossesList");
const explainerModalEl = document.getElementById("explainerModal");
const wordPopupEl = document.getElementById("wordPopup");
const popupWordEl = document.getElementById("popupWord");
const popupDefinitionEl = document.getElementById("popupDefinition");
const popupGrammarEl = document.getElementById("popupGrammar");
const popupCloseEl = document.getElementById("popupClose");
const popupExplainBtn = document.getElementById("popupExplainBtn");
const popupListenBtn = document.getElementById("popupListenBtn");
const closeExplainerBtn = document.getElementById("closeExplainer");

// Audio player elements
const audioEl = document.getElementById("latinAudio");
const playPauseBtn = document.getElementById("playPauseBtn");
const progressBar = document.getElementById("progressBar");
const audioProgress = document.querySelector(".audio-progress");
const currentTimeEl = document.getElementById("currentTime");
const durationEl = document.getElementById("duration");

let currentPopupToken = null;
let currentPopupSentenceId = null;
let allGlosses = [];
let currentHighlightedWord = null;
let allWordElements = [];

// Pre-process glosses to group them
let glossGroups = {}; // Map 'sentId-tokenId' -> glossGroupId

function preprocessGlosses() {
  glossGroups = {};

  allSentences.forEach(sentence => {
    let currentGlossText = null;
    let currentGlossId = null;

    sentence.tokens.forEach(token => {
      if (token.gloss && token.gloss.trim() !== '') {
        if (token.gloss === currentGlossText) {
          // Continue previous gloss
          glossGroups[`${sentence.sentence_id}-${token.id}`] = currentGlossId;
        } else {
          // Start new gloss
          currentGlossText = token.gloss;
          currentGlossId = `gloss-${sentence.sentence_id}-${token.id}`;
          glossGroups[`${sentence.sentence_id}-${token.id}`] = currentGlossId;
        }
      } else {
        currentGlossText = null;
        currentGlossId = null;
      }
    });
  });
}

function renderFullText() {
  fullTextEl.innerHTML = "";
  allWordElements = [];

  let previousParagraphId = null;

  allSentences.forEach((sentence, sentIdx) => {
    // Add paragraph break if starting a new paragraph
    if (previousParagraphId !== null && sentence.paragraph_id !== previousParagraphId) {
      const paraBreak = document.createElement("span");
      paraBreak.className = "paragraph-break";
      fullTextEl.appendChild(paraBreak);
    }
    previousParagraphId = sentence.paragraph_id;
    sentence.tokens.forEach(token => {
      const span = document.createElement("span");
      span.textContent = token.form;
      span.className = "latin-word";
      span.dataset.sentenceId = sentIdx;
      span.dataset.tokenId = token.id;

      // Handle punctuation - display but don't make interactive
      if (token.upos === "PUNCT") {
        span.style.cursor = 'default';
        span.dataset.isPunct = "true";
        fullTextEl.appendChild(span);
        fullTextEl.appendChild(document.createTextNode(" "));
        return;
      }

      // Store reference for audio highlighting
      if (token.audio_start !== null && token.audio_start !== undefined) {
        span.dataset.audioStart = token.audio_start;
        span.dataset.audioEnd = token.audio_end;
        allWordElements.push({
          element: span,
          start: token.audio_start,
          end: token.audio_end,
          token: token,
          sentenceId: sentIdx
        });
      }

      // Check if word has gloss
      const glossGroupId = glossGroups[`${sentence.sentence_id}-${token.id}`];
      if (glossGroupId) {
        span.classList.add("has-gloss");
        span.dataset.glossId = glossGroupId;

        // Single-click to scroll to gloss
        span.addEventListener("click", (e) => {
          e.preventDefault();
          scrollToGloss(glossGroupId);
        });
      }

      // Add double-click handler for definition (not for punctuation)
      if (token.upos !== "PUNCT") {
        span.addEventListener("dblclick", (e) => {
          e.preventDefault();
          e.stopPropagation(); // Prevent bubbling to avoid immediate close
          showWordPopup(token, sentIdx);
        });
      }

      fullTextEl.appendChild(span);

      // Add space after word, but not before punctuation
      const nextToken = sentence.tokens[sentence.tokens.indexOf(token) + 1];
      if (!nextToken || nextToken.upos !== "PUNCT") {
        fullTextEl.appendChild(document.createTextNode(" "));
      }
    });

    // Add space after sentence (sentences flow together in same paragraph)
    fullTextEl.appendChild(document.createTextNode(" "));
  });

}

function renderGlosses() {
  glossesListEl.innerHTML = "";
  allGlosses = [];

  // We'll rebuild the list based on the groups we identified
  // But we need to iterate to maintain order

  let processedGlossIds = new Set();

  allSentences.forEach(sentence => {
    sentence.tokens.forEach(token => {
      const glossGroupId = glossGroups[`${sentence.sentence_id}-${token.id}`];

      if (glossGroupId && !processedGlossIds.has(glossGroupId)) {
        // Found a new gloss group
        processedGlossIds.add(glossGroupId);

        // Find all tokens in this group to construct the title
        // We can look ahead in the current sentence (assuming glosses don't span sentences for now)
        const groupTokens = [];
        // Simple lookahead in current sentence
        for (let i = sentence.tokens.indexOf(token); i < sentence.tokens.length; i++) {
          const t = sentence.tokens[i];
          if (glossGroups[`${sentence.sentence_id}-${t.id}`] === glossGroupId) {
            groupTokens.push(t.form);
          } else {
            break; // End of this group
          }
        }

        const glossEntry = {
          id: glossGroupId,
          word: groupTokens.join(" "),
          text: token.gloss,
          sentenceId: sentence.sentence_id
        };
        allGlosses.push(glossEntry);
      }
    });
  });

  // Render glosses
  allGlosses.forEach(gloss => {
    const glossItem = document.createElement("div");
    glossItem.className = "gloss-item";
    glossItem.id = gloss.id;

    const glossWord = document.createElement("div");
    glossWord.className = "gloss-word";
    glossWord.textContent = gloss.word;

    const glossText = document.createElement("div");
    glossText.className = "gloss-text";
    glossText.textContent = gloss.text;

    glossItem.appendChild(glossWord);
    glossItem.appendChild(glossText);
    glossesListEl.appendChild(glossItem);
  });
}

function scrollToGloss(glossId) {
  const glossElement = document.getElementById(glossId);
  if (glossElement) {
    glossElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
    // Highlight briefly
    glossElement.style.backgroundColor = '#e3f2fd';
    setTimeout(() => {
      glossElement.style.backgroundColor = '#f8f9fa';
    }, 1500);
  }
}

function showWordPopup(token, sentenceId) {
  currentPopupToken = token;
  currentPopupSentenceId = sentenceId;
  console.log(`🟢 showWordPopup called. Setting currentPopupSentenceId to:`, currentPopupSentenceId);

  const sentence = allSentences[sentenceId];
  console.log(`📖 Popup for word "${token.form}" in sentence index ${sentenceId} (sentence_id=${sentence.sentence_id}): "${sentence.text}"`);

  // Set word
  popupWordEl.textContent = token.form;

  // Set definition
  if (token.definition && token.definition !== "") {
    popupDefinitionEl.textContent = token.definition;
    popupDefinitionEl.style.display = "block";
  } else {
    popupDefinitionEl.textContent = "(no definition available)";
    popupDefinitionEl.style.display = "block";
  }

  // Hide grammar info
  popupGrammarEl.style.display = "none";

  // Show popup
  wordPopupEl.style.display = "flex";
}

function hideWordPopup() {
  console.log('🔴 hideWordPopup called. Clearing currentPopupSentenceId (was:', currentPopupSentenceId, ')');
  console.trace(); // Log stack trace to see who called it
  wordPopupEl.style.display = "none";
  currentPopupToken = null;
  currentPopupSentenceId = null;
}

function showExplainerModal(sentenceIndex) {
  hideWordPopup();
  currentSentenceIndex = sentenceIndex;
  renderSentence(allSentences[currentSentenceIndex]);
  explainerModalEl.style.display = "flex";
}

function hideExplainerModal() {
  explainerModalEl.style.display = "none";
}

// Popup event handlers
popupCloseEl.addEventListener("click", hideWordPopup);
wordPopupEl.addEventListener("click", (e) => {
  if (e.target === wordPopupEl) {
    hideWordPopup();
  }
});

popupExplainBtn.addEventListener("click", () => {
  if (currentPopupSentenceId !== null) {
    showExplainerModal(currentPopupSentenceId);
  }
});

popupListenBtn.addEventListener("click", (e) => {
  e.stopPropagation();
  if (currentPopupSentenceId !== null) {
    const sentenceId = currentPopupSentenceId; // Store ID before clearing
    hideWordPopup();
    playSentenceAudio(sentenceId);
  }
});

// Explainer modal event handlers
closeExplainerBtn.addEventListener("click", hideExplainerModal);
explainerModalEl.addEventListener("click", (e) => {
  if (e.target === explainerModalEl) {
    hideExplainerModal();
  }
});

// --------------------------------------------------------------------
// 6. AUDIO PLAYER & SYNCHRONIZATION
// --------------------------------------------------------------------

function formatTime(seconds) {
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins}:${secs.toString().padStart(2, '0')}`;
}

let currentHighlightedSentence = null;
let sentenceEndTime = null;

function playSentenceAudio(sentenceId) {
  // Find all words in this sentence with timestamps
  const sentenceWords = allWordElements.filter(w => w.sentenceId === sentenceId);

  if (sentenceWords.length === 0) {
    alert("This sentence doesn't have audio timestamps yet.");
    return;
  }

  // Sort by start time
  sentenceWords.sort((a, b) => a.start - b.start);

  // Get start and end times
  const startTime = sentenceWords[0].start;
  const endTime = sentenceWords[sentenceWords.length - 1].end;

  // Set up to stop at end of sentence
  sentenceEndTime = endTime;

  // Ensure audio is loaded
  if (audioEl.readyState >= 1) { // HAVE_METADATA
    try {
      audioEl.currentTime = startTime;
      audioEl.play().catch(e => console.error("Error playing audio:", e));
    } catch (e) {
      console.error("Error setting currentTime:", e);
    }
  } else {
    audioEl.addEventListener('loadedmetadata', function seekOnLoad() {
      audioEl.currentTime = startTime;
      audioEl.play().catch(e => console.error("Error playing audio:", e));
      audioEl.removeEventListener('loadedmetadata', seekOnLoad);
    }, { once: true });
  }
}

function updateWordHighlight(currentTime) {
  // Find word that should be highlighted at current time
  let currentWord = null;
  let currentSentenceId = null;

  for (const wordData of allWordElements) {
    if (currentTime >= wordData.start && currentTime <= wordData.end) {
      currentWord = wordData.element;
      currentSentenceId = wordData.element.dataset.sentenceId;
      console.log(`🎯 Highlighting at ${currentTime.toFixed(3)}s: "${wordData.token.form}" (${wordData.start}-${wordData.end})`);
      break;
    }
  }

  if (!currentWord && allWordElements.length > 0) {
    // Log when no word is highlighted
    const closestWord = allWordElements.reduce((prev, curr) => {
      const prevDiff = Math.abs(prev.start - currentTime);
      const currDiff = Math.abs(curr.start - currentTime);
      return currDiff < prevDiff ? curr : prev;
    });
    console.log(`⚪ No match at ${currentTime.toFixed(3)}s. Closest: "${closestWord.token.form}" at ${closestWord.start}-${closestWord.end}`);
  }

  // Update sentence highlighting if we moved to a different sentence
  if (currentSentenceId !== currentHighlightedSentence) {
    // Remove old sentence highlighting
    document.querySelectorAll('.latin-word.audio-playing').forEach(el => {
      el.classList.remove('audio-playing');
    });

    // Add new sentence highlighting
    if (currentSentenceId !== null) {
      document.querySelectorAll(`.latin-word[data-sentence-id="${currentSentenceId}"]`).forEach(el => {
        // Only highlight words that have timestamps
        if (el.dataset.audioStart) {
          el.classList.add('audio-playing');
        }
      });

      // Scroll to the current word
      if (currentWord) {
        currentWord.scrollIntoView({ behavior: 'smooth', block: 'center', inline: 'nearest' });
      }
    }

    currentHighlightedSentence = currentSentenceId;
  }
}

// Audio event listeners
playPauseBtn.addEventListener('click', () => {
  if (audioEl.paused) {
    audioEl.play();
  } else {
    audioEl.pause();
  }
});

audioEl.addEventListener('play', () => {
  playPauseBtn.textContent = '⏸ Pause';
});

audioEl.addEventListener('pause', () => {
  playPauseBtn.textContent = '▶ Play';
});

audioEl.addEventListener('timeupdate', () => {
  const currentTime = audioEl.currentTime;
  const duration = audioEl.duration;

  // Check if we need to stop at sentence end
  if (sentenceEndTime !== null && currentTime >= sentenceEndTime) {
    audioEl.pause();
    sentenceEndTime = null;
  }

  // Update progress bar
  if (duration > 0) {
    const percentage = (currentTime / duration) * 100;
    progressBar.style.width = percentage + '%';
  }

  // Update time display
  currentTimeEl.textContent = formatTime(currentTime);

  // Update word highlighting
  updateWordHighlight(currentTime);
});

audioEl.addEventListener('loadedmetadata', () => {
  durationEl.textContent = formatTime(audioEl.duration);
});

audioEl.addEventListener('ended', () => {
  playPauseBtn.textContent = '▶ Play';
  document.querySelectorAll('.latin-word.audio-playing').forEach(el => {
    el.classList.remove('audio-playing');
  });
  currentHighlightedSentence = null;
});

// Click on progress bar to seek
audioProgress.addEventListener('click', (e) => {
  const rect = audioProgress.getBoundingClientRect();
  const clickX = e.clientX - rect.left;
  const percentage = clickX / rect.width;
  audioEl.currentTime = percentage * audioEl.duration;
});

// Load JSON data and initialize
async function loadData() {
  try {
    const response = await fetch('ch4_parsed_final.json');
    allSentences = await response.json();

    // Preprocess glosses
    preprocessGlosses();

    // Render full text in reader mode
    renderFullText();

    // Render glosses in the right pane
    renderGlosses();

    // Render grammar examples tab
    renderGrammarTab();

    // Initialize tab switching
    // Initialize tab switching moved to end of file
  } catch (error) {
    console.error('Error loading data:', error);
    fullTextEl.textContent = 'Error loading data. Please make sure ch4_parsed_final.json is in the same directory.';
  }
}

// Initialize
// Initialize
initializeTabs();
loadData();

// --------------------------------------------------------------------
// 7. GRAMMAR EXAMPLES TAB
// --------------------------------------------------------------------

const grammarListEl = document.getElementById("grammarList");
let grammarExamples = {};
let activeGrammarHighlights = {};

function collectGrammarExamples() {
  const examples = {};

  allSentences.forEach((sentence, sentIdx) => {
    sentence.tokens.forEach(token => {
      if (token.grammar_example && typeof token.grammar_example === 'string' && token.grammar_example.trim() !== '') {
        const exampleName = token.grammar_example.trim();

        if (!examples[exampleName]) {
          examples[exampleName] = [];
        }

        examples[exampleName].push({
          sentenceIdx: sentIdx,
          tokenId: token.id,
          form: token.form,
          element: null  // Will be populated when we find the DOM element
        });
      }
    });
  });

  return examples;
}

function renderGrammarTab() {
  grammarListEl.innerHTML = "";
  grammarExamples = collectGrammarExamples();

  if (Object.keys(grammarExamples).length === 0) {
    grammarListEl.innerHTML = '<p style="color: #999; padding: 1rem;">No grammar examples yet.</p>';
    return;
  }

  Object.keys(grammarExamples).forEach(exampleName => {
    const grammarItem = document.createElement("div");
    grammarItem.className = "grammar-item";

    // Title
    const title = document.createElement("div");
    title.className = "grammar-title";
    title.textContent = exampleName;

    // Video placeholder
    const video = document.createElement("div");
    video.className = "grammar-video";
    video.textContent = "📹 Video placeholder";

    // Toggle switch
    const toggle = document.createElement("div");
    toggle.className = "grammar-toggle";

    const switchLabel = document.createElement("label");
    switchLabel.className = "grammar-switch";

    const input = document.createElement("input");
    input.type = "checkbox";
    input.dataset.grammarExample = exampleName;
    input.addEventListener('change', (e) => {
      toggleGrammarHighlight(exampleName, e.target.checked);
    });

    const slider = document.createElement("span");
    slider.className = "grammar-slider";

    switchLabel.appendChild(input);
    switchLabel.appendChild(slider);

    const labelText = document.createElement("label");
    labelText.textContent = `Highlight ${exampleName} in text`;
    labelText.style.cursor = "pointer";
    labelText.addEventListener('click', () => {
      input.checked = !input.checked;
      input.dispatchEvent(new Event('change'));
    });

    toggle.appendChild(switchLabel);
    toggle.appendChild(labelText);

    grammarItem.appendChild(title);
    grammarItem.appendChild(video);
    grammarItem.appendChild(toggle);

    grammarListEl.appendChild(grammarItem);
  });
}

function toggleGrammarHighlight(exampleName, isEnabled) {
  const examples = grammarExamples[exampleName];

  if (!examples) return;

  if (isEnabled) {
    // Highlight all words for this grammar example
    examples.forEach(ex => {
      const selector = `.latin-word[data-sentence-id="${ex.sentenceIdx}"][data-token-id="${ex.tokenId}"]`;
      const element = document.querySelector(selector);

      if (element) {
        element.classList.add('grammar-highlighted');
        console.log(`✅ Highlighted "${ex.form}" for ${exampleName}`);
      }
    });

    activeGrammarHighlights[exampleName] = true;
  } else {
    // Remove highlight
    examples.forEach(ex => {
      const selector = `.latin-word[data-sentence-id="${ex.sentenceIdx}"][data-token-id="${ex.tokenId}"]`;
      const element = document.querySelector(selector);

      if (element) {
        element.classList.remove('grammar-highlighted');
      }
    });

    delete activeGrammarHighlights[exampleName];
  }
}

// Tab switching - initialize after DOM is ready
function initializeTabs() {
  console.log('Initializing tabs...');
  document.querySelectorAll('.glosses-tab').forEach(tab => {
    tab.addEventListener('click', () => {
      const tabName = tab.dataset.tab;
      console.log('Tab clicked:', tabName);

      // Update tab buttons
      document.querySelectorAll('.glosses-tab').forEach(t => t.classList.remove('active'));
      tab.classList.add('active');

      // Update tab content
      document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));

      if (tabName === 'glosses') {
        document.getElementById('glossesTabContent').classList.add('active');
      } else if (tabName === 'grammar') {
        document.getElementById('grammarTabContent').classList.add('active');
      }
    });
  });
}
