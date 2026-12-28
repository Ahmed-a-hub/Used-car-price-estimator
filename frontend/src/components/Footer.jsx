import { TEAM } from "../team.js";

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container">
        <strong>Used Car Price Intelligence &amp; Market Analytics System</strong>
        <p>{TEAM.map((member) => member.name).join(" · ")}</p>
        <p>CS4135 Data Science Technologies. Prices are estimates based on asking prices in online ads.</p>
      </div>
    </footer>
  );
}
