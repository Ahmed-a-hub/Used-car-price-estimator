// Confidence level, warnings and assumptions. Used by the estimator and depreciation pages.
const LEVELS = { Medium: "medium", Low: "low", "Very low": "very-low" };

export default function TrustNotes({ result }) {
  return (
    <>
      <p>
        Confidence: <span className={`badge ${LEVELS[result.confidence]}`}>{result.confidence}</span>
      </p>
      {result.warnings.length > 0 && (
        <div className="warning-box">
          <strong>⚠ Please be careful with this estimate</strong>
          <ul>{result.warnings.map((warning) => <li key={warning}>{warning}</li>)}</ul>
        </div>
      )}
      {result.notes.length > 0 && (
        <ul className="muted notes">{result.notes.map((note) => <li key={note}>{note}</li>)}</ul>
      )}
    </>
  );
}
