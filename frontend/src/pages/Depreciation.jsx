import { CartesianGrid, LabelList, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useCarRequest } from "../api.js";
import CarForm from "../components/CarForm.jsx";
import ErrorMessage from "../components/ErrorMessage.jsx";
import Loader from "../components/Loader.jsx";
import TrustNotes from "../components/TrustNotes.jsx";

const yearName = (year) => (year === 0 ? "Now" : `+${year} yr`);

function Result({ car, result }) {
  const last = result.years.at(-1);
  // Write the value only at the start and the end of the line. The table below has all values.
  const chartData = result.years.map((row, i) => ({
    ...row, endLabel: i === 0 || i === 5 ? `${row.price_lakh.toFixed(1)} lakh` : "",
  }));

  return (
    <section className="card">
      <h2>{car.year} {car.make} {car.model}</h2>
      <p>Estimated to lose <strong>{last.lost_pct}%</strong> of its value in 5 years, at 15,000 km per year.</p>
      <ResponsiveContainer width="100%" height={260}>
        <LineChart data={chartData} margin={{ top: 24, right: 36, left: 0, bottom: 0 }}>
          <CartesianGrid vertical={false} stroke="#e7e7e7" />
          <XAxis dataKey="years_from_now" padding={{ left: 32 }} tickFormatter={yearName} tickLine={false} stroke="#8996a3" tick={{ fill: "#566270", fontSize: 13 }} />
          <YAxis domain={[0, "auto"]} width={44} tickLine={false} axisLine={false} tick={{ fill: "#566270", fontSize: 13 }} />
          <Tooltip labelFormatter={yearName} formatter={(value) => [`${value} lakh PKR`, "Estimated value"]} />
          <Line dataKey="price_lakh" stroke="var(--series-1)" strokeWidth={2} isAnimationActive={false}
            dot={{ r: 4, fill: "var(--series-1)", stroke: "#fff", strokeWidth: 2 }} activeDot={{ r: 6 }}>
            <LabelList dataKey="endLabel" position="top" fill="#17212b" fontSize={13} offset={10} />
          </Line>
        </LineChart>
      </ResponsiveContainer>
      <p className="muted">Estimated value in lakh PKR.</p>
      <div className="table-wrap">
        <table>
          <thead><tr><th>Year</th><th>Mileage</th><th>Value (lakh)</th><th>Lost</th></tr></thead>
          <tbody>
            {result.years.map((row) => (
              <tr key={row.years_from_now}>
                <td>{yearName(row.years_from_now)}</td>
                <td>{row.mileage_km.toLocaleString("en-US")} km</td>
                <td>{row.price_lakh.toFixed(1)}</td>
                <td>{row.lost_pct.toFixed(1)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <TrustNotes result={result} />
      <p className="muted">
        This is not a forecast of the market. We ask the model what the same car would cost today if it were older and
        had more mileage. It does not include inflation, tax changes or the car's condition.
      </p>
    </section>
  );
}

export default function Depreciation() {
  const { result, car, error, loading, send } = useCarRequest("/api/depreciation");

  return (
    <>
      <h1>Depreciation</h1>
      <p className="lead">See how much value a car may lose over the next 5 years.</p>
      <div className="split">
        <CarForm onSubmit={send} loading={loading} serverErrors={error?.fields} buttonText="Show depreciation" />
        <div aria-live="polite">
          {loading && <Loader text="Calculating" />}
          {error && <ErrorMessage message={error.message} />}
          {result && <Result car={car} result={result} />}
          {!loading && !error && !result && <p className="card muted">The chart and table will appear here.</p>}
        </div>
      </div>
    </>
  );
}
