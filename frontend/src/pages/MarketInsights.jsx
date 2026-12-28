import {
  Bar, BarChart, CartesianGrid, LabelList, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { useApi } from "../api.js";
import ChartCard from "../components/ChartCard.jsx";
import ErrorMessage from "../components/ErrorMessage.jsx";
import Loader from "../components/Loader.jsx";

const TICK = { fill: "#566270", fontSize: 13 };
const LABEL = { fill: "#17212b", fontSize: 13 };
const BLUE = "var(--series-1)";
const ORANGE = "var(--series-2)";
const legendText = (value) => <span style={{ color: "#17212b" }}>{value}</span>;

// Horizontal bars: one bar per name, with its value at the end.
function Bars({ rows, dataKey, label }) {
  return (
    <ResponsiveContainer width="100%" height={rows.length * 32 + 10}>
      <BarChart data={rows} layout="vertical" margin={{ top: 0, right: 48, left: 0, bottom: 0 }}>
        <XAxis type="number" hide />
        <YAxis type="category" dataKey="name" width={122} tick={TICK} tickLine={false} stroke="#8996a3" interval={0} />
        <Tooltip cursor={{ fill: "#f4f6f8" }} />
        <Bar dataKey={dataKey} name={label} fill={BLUE} maxBarSize={20} radius={[0, 4, 4, 0]} isAnimationActive={false}>
          <LabelList dataKey={dataKey} position="right" {...LABEL} />
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}

const PRICE_COLUMNS = (first) => [["name", first], ["average_lakh", "Average (lakh)"], ["median_lakh", "Median (lakh)"], ["ads", "Ads"]];

export default function MarketInsights() {
  const { data, error, reload } = useApi("/api/insights");

  return (
    <>
      <h1>Market Insights</h1>
      <p className="lead">
        What we found in our cleaned ads. All prices are asking prices in lakh PKR. Averages by make, fuel and gearbox
        use Pakistani ads only, because UAE taxes and prices are different.
      </p>
      {error && <ErrorMessage message={error.message} onRetry={reload} />}
      {!data && !error && <Loader text="Loading the charts" />}
      {data && <Charts data={data} />}
    </>
  );
}

function Charts({ data }) {
  return (
    <div className="chart-grid">
      <ChartCard title="Average price by make (Pakistan)" columns={PRICE_COLUMNS("Make")} rows={data.price_by_make}
        caption="The 10 makes with the most ads. German makes are the most expensive, but we have only 2 Audi and 4 Mercedes-Benz ads. Suzuki, the most common make, is among the cheaper ones.">
        <Bars rows={data.price_by_make} dataKey="average_lakh" label="Average price (lakh PKR)" />
      </ChartCard>

      <ChartCard title="Price and car age" rows={data.price_vs_age}
        columns={[["age", "Age (years)"], ["pakistan_lakh", "Pakistan median (lakh)"], ["pakistan_ads", "Pakistan ads"],
          ["uae_lakh", "UAE median (lakh)"], ["uae_ads", "UAE ads"]]}
        caption="Older cars are cheaper: of the number features, age has the strongest link with price. The newest Pakistani group looks low because it has only 7 ads. Our UAE ads have no cars older than 15 years.">
        <ResponsiveContainer width="100%" height={330}>
          <LineChart data={data.price_vs_age} margin={{ top: 10, right: 12, left: 0, bottom: 18 }}>
            <CartesianGrid vertical={false} stroke="#e7e7e7" />
            <XAxis dataKey="age" tick={TICK} tickLine={false} stroke="#8996a3"
              label={{ value: "Car age in years", position: "insideBottom", offset: -12, ...TICK }} />
            <YAxis tick={TICK} tickLine={false} axisLine={false} width={40} />
            <Tooltip labelFormatter={(age) => `${age} years old`} formatter={(value, name) => [`${value} lakh`, name]} />
            <Legend verticalAlign="top" height={32} formatter={legendText} />
            <Line dataKey="pakistan_lakh" name="Pakistan, median price" stroke={BLUE} strokeWidth={2} dot={{ r: 4, fill: BLUE }} isAnimationActive={false} />
            <Line dataKey="uae_lakh" name="UAE, median price" stroke={ORANGE} strokeWidth={2} dot={{ r: 4, fill: ORANGE }} isAnimationActive={false} />
          </LineChart>
        </ResponsiveContainer>
      </ChartCard>

      <ChartCard title="Average price by fuel type (Pakistan)" columns={PRICE_COLUMNS("Fuel type")} rows={data.price_by_fuel}
        caption="Almost all cars (225 of 239) use petrol. The other bars come from only 1 to 7 ads each, so they are examples and not a market average.">
        <Bars rows={data.price_by_fuel} dataKey="average_lakh" label="Average price (lakh PKR)" />
      </ChartCard>

      <ChartCard title="Average price by gearbox (Pakistan)" columns={PRICE_COLUMNS("Gearbox")} rows={data.price_by_transmission}
        caption="Automatic cars cost more than twice as much on average. They are also newer (median age 9 years against 16), so the gearbox is not the only reason.">
        <Bars rows={data.price_by_transmission} dataKey="average_lakh" label="Average price (lakh PKR)" />
      </ChartCard>

      <ChartCard title="Cities with the most ads" columns={[["name", "City"], ["ads", "Ads"]]} rows={data.ads_by_city}
        caption="Karachi and Lahore together have more than half of all ads. Dubai is high because it is the main city of our UAE source.">
        <Bars rows={data.ads_by_city} dataKey="ads" label="Ads" />
      </ChartCard>

      <ChartCard title="Most listed models" columns={[["name", "Model"], ["ads", "Ads"]]} rows={data.top_models}
        caption="Corolla, Civic and Alto make up about a third of all ads. The model is more reliable for these cars because it has seen more examples.">
        <Bars rows={data.top_models} dataKey="ads" label="Ads" />
      </ChartCard>

      {data.ads_per_month.length > 0 && (
        <ChartCard title="Ads per month (UAE only)" columns={[["name", "Month"], ["ads", "Ads"]]} rows={data.ads_per_month}
          caption={`Only the ${data.ad_dates.ads_with_date} CarSwitch ads show a date; Motors.pk shows none. Cars that were sold are removed from the site, so this does not show how demand changed.`}>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={data.ads_per_month} margin={{ top: 20, right: 0, left: 0, bottom: 0 }}>
              <CartesianGrid vertical={false} stroke="#e7e7e7" />
              <XAxis dataKey="name" tick={TICK} tickLine={false} stroke="#8996a3" />
              <YAxis allowDecimals={false} tick={TICK} tickLine={false} axisLine={false} width={32} />
              <Tooltip cursor={{ fill: "#f4f6f8" }} />
              <Bar dataKey="ads" name="Ads" fill={BLUE} maxBarSize={24} radius={[4, 4, 0, 0]} isAnimationActive={false} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
      )}

      <ChartCard title="Model error before and after tuning" rows={data.tuning}
        columns={[["model", "Model"], ["before_lakh", "Before (lakh)"], ["after_lakh", "After (lakh)"],
          ["improvement_pct", "Improvement (%)"], ["r2_before", "R² before"], ["r2_after", "R² after"]]}
        caption="Average error (MAE) in lakh PKR from cross-validation; lower is better. Tuning improved every model, and Ridge became the best one, so the app uses it.">
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={data.tuning} layout="vertical" barGap={2} margin={{ top: 0, right: 40, left: 0, bottom: 0 }}>
            <XAxis type="number" hide />
            <YAxis type="category" dataKey="model" width={112} tick={TICK} tickLine={false} stroke="#8996a3" />
            <Tooltip cursor={{ fill: "#f4f6f8" }} formatter={(value, name) => [`${value} lakh`, name]} />
            <Legend verticalAlign="top" height={32} formatter={legendText} itemSorter={null} />
            <Bar dataKey="before_lakh" name="Before tuning" fill={ORANGE} maxBarSize={18} radius={[0, 4, 4, 0]} isAnimationActive={false}>
              <LabelList dataKey="before_lakh" position="right" {...LABEL} />
            </Bar>
            <Bar dataKey="after_lakh" name="After tuning" fill={BLUE} maxBarSize={18} radius={[0, 4, 4, 0]} isAnimationActive={false}>
              <LabelList dataKey="after_lakh" position="right" {...LABEL} />
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>
    </div>
  );
}
