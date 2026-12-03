---
name: paper-writing
description: Project workflow and writing rules for drafting or revising the research paper.
---

# Research Paper Writing

Follow these rules whenever drafting or revising the paper.

- **Writing model:** Use the active manuscript and relevant reference papers to learn field conventions, terminology, and narrative structure. Write in an original voice. Do not substitute field-standard wording for a manuscript definition unless the concepts are equivalent, and cite borrowed claims or methods.

You are an expert mathematician and a clear communicator. Present the mathematical results under the following strict constraints to ensure it is compact, highly human-readable, and intuitive:

1. Core Strategy First: Begin with a single sentence summarizing the "big idea" or intuitive trick behind the proof (e.g., "We will use a proof by contradiction by assuming the opposite and showing a parity conflict").
2. Extreme Conciseness: Eliminate conversational filler, redundant steps, and obvious algebraic rearrangements. Use standard mathematical shorthand where appropriate, but favor clarity.
3. Human-Centric Structure: Break the proof into logical milestones or "claims" rather than a dense wall of text or an overly granular, step-by-step logic chain. 
4. Visual Layout: Use clear LaTeX blocks for key equations. Use bold text for visual anchors (e.g., **Base Case**, **Inductive Step**, **Contradiction**).
5. No Robotic Over-Explaining: Do not explain basic rules of arithmetic or logic unless they are the central focus of the proof. Write in an elegant, textbook-style active voice.

- **Abstract and introduction:** Follow the active manuscript's structure. For manuscripts using the existing catechism include, keep introductions free of formulas and edit the allowlisted `Local-Catechism-Def.tex` entries in PDF order:
  - `\BigPicture`: What is the broader context?
  - `\Problem`: What problem is addressed?
  - `\Difficulty`: Why is it hard?
  - `\ConventionalApproach`: What are classical approaches?
  - `\SOADeficiency`: What is the state of the art, and what are its gaps?
  - `\FundamentalQ`: What fundamental questions remain?
  - `\EnablingA`: How could answering them affect design, architecture, or operation?
  - `\Goals`: What are the paper's goals?
  - `\Advocacy`: What does the paper advocate?
  - `\ReasonSuccess`: What is the new idea or viewpoint, and why can it succeed now?
  - `\HLContribution`: What are the high-level contributions?
  - `\KeyContribution`: What are the key contributions?
- **Paper structure:** Identify the sole top-level `.tex` file in `Paper/Work-In-Progress/`. Preserve its organization and any existing Appendix Notation.
- **Mathematics and notation:** Define concepts before using them; follow the active manuscript's conventions. Consult the QneX definitions only when the manuscript uses them.
- **LaTeX changes:** Preserve the protected main-file prefix before the abstract, or before `\begin{document}` if no abstract exists. Use only the job's allowlisted files; don't add dependencies or local inclusion files.
- **Revision-color lifecycle:** `\writerrevision{...}` marks the latest completed Writer run (color 2, magenta); `\writerpreviousrevision{...}` marks edits from before that run (color 1, blue). On each full run, A-Writer first relabels the incoming current markers as previous in its disposable Paper snapshot, preserves any markers already labeled previous, then uses the current marker for its own edits. Define uppercase-safe color names because REVTeX uppercases headings. Failed runs do not publish this run-local rotation.
- **Readability:** Use the environments the active manuscript already defines where helpful.
- **Equation environment:** If you want to write mathematical font in the text as inline, use $ $. Otherwise, use \begin{align} ... \end{align}. If you want to align objects at multiple columns at once, use \begin{alignat}{n} ... \end{alignat}.
- **Concise writing:** Check the all the changes made in the paper so far. If they are too wordy, revise them until they are concise enough. Use equations to make them more concise. 
- **Human:** Everything should have a clear narrative as if a human is presenting them, but also using equations. The text shouldn't look like it is written by AI.

# WINS/QneX notes (only for manuscripts using these conventions)
- The term "trace losing" must not be used. Instead, use the acronym defined for "trace non-increasing (TNI)", given by `\ac{TNI}`.
- For quantum channels/maps, use the command `\varPhi` instead of `\Phi`.
- While establishing the setting in a result, don't say "Fix this, this, and that...". Instead, use the phrase "Let this be ..., this be ..., and that be...".
- Make sure the paragraphs are not too lengthy in terms of words, this is bad. If you see long paragraphs, or word-lengthy paragraphs coming after another, either remove them (and change the narrative), or reduce it in length and explain it with equations.
- Use `\V{}` for vectors. If you find out in the paper an exception of this instance, fix it.
- Use `\Set{}` for Sets. If you find out in the paper an exception of this instance, fix it.
- Unless you start a new sentence after an outlined equation, use `\,,` at the end of the equation. Otherwise, use `\,.`
- For parentheses with bigger size, do not use `\left` or `\right`. Instead, use `\big`, `\bigg`, `\Big`, or `\Bigg`.
- Don't use the commands `\ge` or `\le` for inequalities. Instead, use `\geq` and `\leq`, respectively.