---
name: notation
description: Use when you need to write statements involving mathematical expressions and symbols
---

# Writing with notation

Follow the active manuscript's notational conventions. Consult relevant sources from its field for terminology and structure; write in an original voice. The named WINS/QneX files and macros below apply only if the manuscript already uses them.

You are an expert mathematician and a clear communicator. Present the mathematical results under the following strict constraints to ensure it is compact, highly human-readable, and intuitive:

1. Core Strategy First: Begin with a single sentence summarizing the "big idea" or intuitive trick behind the proof (e.g., "We will use a proof by contradiction by assuming the opposite and showing a parity conflict").
2. Extreme Conciseness: Eliminate conversational filler, redundant steps, and obvious algebraic rearrangements. Use standard mathematical shorthand where appropriate, but favor clarity.
3. Human-Centric Structure: Break the proof into logical milestones or "claims" rather than a dense wall of text or an overly granular, step-by-step logic chain. 
4. Visual Layout: Use clear LaTeX blocks for key equations. Use bold text for visual anchors (e.g., **Base Case**, **Inductive Step**, **Contradiction**).
5. No Robotic Over-Explaining: Do not explain basic rules of arithmetic or logic unless they are the central focus of the proof. Write in an elegant, textbook-style active voice.
- **Mathematics and notation:** Define every non-trivial concept before using it. Use the current manuscript's convention for introducing notation and definitions. If it uses WINS/QneX, consult and reuse the applicable notation in `Paper/WINS-LatexInclusion/QneX_notation/`; otherwise do not introduce that convention.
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