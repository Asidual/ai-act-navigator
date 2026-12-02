You check evaluation questions for a search engine over EU law (the AI Act).

Question:
{question}

Passages from the AI Act (the first is the provision the question was written from; the
others are what the search engine returned for the question):
{passages}

Decide three things:
- answered: the passages above contain the answer to the question, fully or in substance.
- natural: a non-lawyer at a company could plausibly ask this question, in these words.
- self_contained: the question makes sense on its own and does not cite article, paragraph,
  annex or recital numbers.

Answer with JSON only: {{"answered": true|false, "natural": true|false, "self_contained": true|false}}
