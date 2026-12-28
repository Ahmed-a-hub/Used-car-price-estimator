// A white card with a title, a chart, a caption and the same numbers as a table.
export default function ChartCard({ title, caption, columns, rows, children }) {
  return (
    <section className="card chart-card">
      <h2>{title}</h2>
      {children}
      <p>{caption}</p>
      <details>
        <summary>Show the numbers</summary>
        <div className="table-wrap">
          <table>
            <thead><tr>{columns.map(([key, name]) => <th key={key}>{name}</th>)}</tr></thead>
            <tbody>
              {rows.map((row, i) => (
                <tr key={i}>{columns.map(([key]) => <td key={key}>{row[key] ?? "no ads"}</td>)}</tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
    </section>
  );
}
