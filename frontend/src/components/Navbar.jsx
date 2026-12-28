import { useState } from "react";
import { Link, NavLink } from "react-router-dom";

const PAGES = [
  ["/", "Home"],
  ["/estimate", "Price Estimator"],
  ["/depreciation", "Depreciation"],
  ["/insights", "Market Insights"],
  ["/about", "About"],
];

export default function Navbar() {
  const [open, setOpen] = useState(false); // only used on small screens

  return (
    <header className="navbar">
      <div className="container navbar-inner">
        <Link to="/" className="brand" onClick={() => setOpen(false)}>Used Car Price Intelligence</Link>
        <button className="menu-button" aria-expanded={open} aria-controls="menu" onClick={() => setOpen(!open)}>
          Menu
        </button>
        <nav id="menu" className={open ? "menu open" : "menu"}>
          {PAGES.map(([path, name]) => (
            <NavLink key={path} to={path} end onClick={() => setOpen(false)}>{name}</NavLink>
          ))}
        </nav>
      </div>
    </header>
  );
}
