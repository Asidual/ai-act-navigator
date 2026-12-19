/** What the relevance percentage on each result means. The figures come from
 * docs/MODELS.md (reranker "Separation", embedder "Caveat"); update both together. */
export default function RelevanceHelp() {
  return (
    <details className="explain">
      <summary>What does the relevance % mean?</summary>
      <div className="explain-body">
        <p>
          The percentage is the score of a cross-encoder, <strong>bge-reranker-v2-m3</strong>. It
          reads the question and the chunk together, as one text, and returns one number from 0 to
          1, shown as a percentage and as the bar.
        </p>
        <ul className="explain-scale">
          <li>
            <span className="bar" aria-hidden="true">
              <span style={{ width: "90%" }} />
            </span>
            <span>
              <strong>High</strong>: the chunk addresses the question. Chunks that answer a question
              scored 73–99 % in our measurements.
            </span>
          </li>
          <li>
            <span className="bar" aria-hidden="true">
              <span style={{ width: "45%" }} />
            </span>
            <span>
              <strong>In between</strong>: partly related, for example the same topic without the
              answer.
            </span>
          </li>
          <li>
            <span className="bar" aria-hidden="true">
              <span style={{ width: "2%" }} />
            </span>
            <span>
              <strong>Near 0 %</strong>: unrelated. An off-topic question ("What is the capital of
              France?") scores 0 %.
            </span>
          </li>
        </ul>
        <p>
          It is a model's judgement of how well the chunk answers the question, not the probability
          that an answer is correct.
        </p>
        <p>
          In <strong>Hybrid + rerank</strong> it decides the order: the dense and lexical lists are
          fused (RRF), then the cross-encoder scores the top candidates (the Candidates setting) and
          sorts them. Ask uses this mode. In the other modes the percentage is only shown (the
          Relevance box) and does not change the order.
        </p>
        <p>
          <strong>cosine</strong> is different: the similarity of the e5 vectors of the question
          and of the chunk, each computed on its own. It stays high even for an unrelated question
          (about 0.73, against 0.85–0.88 for questions the corpus answers), so it is shown as a raw
          number, never as a percentage.
        </p>
      </div>
    </details>
  );
}
