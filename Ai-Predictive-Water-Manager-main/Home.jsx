import { useNavigate } from "react-router-dom";

function Home() {
  const navigate = useNavigate();

  return (
    <section className="hero-section">
      <div className="hero-content">
        <h1>Automatic Plant Watering System</h1>

        <p style={{ textAlign: "justify", maxWidth: "600px", margin: "0 auto" }}>
          An intelligent irrigation solution designed to maintain optimal soil
          health. This system leverages real-time sensor data to automate
          hydration, ensuring your plants thrive while minimizing water waste
          and manual effort.
        </p>
        <button
          className="dashboard-btn"
          onClick={() => navigate("/dashboard")}
        >
          Go to Dashboard
        </button>
      </div>
    </section>
  );
}

export default Home;