import { useState } from "react";
import { BrowserRouter } from "react-router-dom";
import Navbar from "../Navebar";
import Home from "../Home";
import Dashboard from "../Dashboard";
import Featurs from "../Featurs";
import History from "../History";
import About from "../About";
import Contact from "../Contact";

function App() {
  const [page, setPage] = useState("home");

  return (
    <BrowserRouter>
      <Navbar setPage={setPage} />
      <main>
        {page === "home" && <Home />}
        {page === "features" && <Featurs />}
        {page === "dashboard" && <Dashboard />}
        {page === "history" && <History />}
        {page === "about" && <About />}
        {page === "contact" && <Contact />}
      </main>
    </BrowserRouter>
  );
}

export default App;