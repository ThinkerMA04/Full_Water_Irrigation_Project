import React from 'react';

export default function Navbar({ setPage }) {
  return (
    <nav style={styles.nav}>
      <div style={styles.logo}>🌱 AutoPlant</div>
      <div style={styles.menu}>
        <a href="#" onClick={(e) => { e.preventDefault(); setPage('home'); }} style={styles.link}>Home</a>
        <a href="#" onClick={(e) => { e.preventDefault(); setPage('features'); }} style={styles.link}>Features</a>
        <a href="#" onClick={(e) => { e.preventDefault(); setPage('dashboard'); }} style={{ ...styles.link, ...styles.dashboardBtn }}>Dashboard</a>
        <a href="#" onClick={(e) => { e.preventDefault(); setPage('history'); }} style={styles.link}>History</a>
        <a href="#" onClick={(e) => { e.preventDefault(); setPage('about'); }} style={styles.link}>About</a>
        <a href="#" onClick={(e) => { e.preventDefault(); setPage('contact'); }} style={styles.link}>Contact</a>
      </div>
    </nav>
  );
}

const styles = {
  nav: {
    backgroundColor: '#166534',
    width: '100%',
    height: '50px',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: '0 2rem',
    position: 'fixed',
    top: 0,
    left: 0,
    zIndex: 1000,
    boxShadow: '0 2px 10px rgba(0, 0, 0, 0.15)',
    boxSizing: 'border-box',
  },
  logo: {
    color: 'white',
    fontWeight: 'bold',
    fontSize: '1.25rem',
    display: 'flex',
    alignItems: 'center',
    gap: '0.5rem',
    cursor: 'pointer',
  },
  menu: {
    display: 'flex',
    alignItems: 'center',
    gap: '1.5rem',
  },
  link: {
    color: '#ffffff',
    textDecoration: 'none',
    fontSize: '0.95rem',
    fontWeight: '500',
    padding: '0.35rem 0.65rem',
    borderRadius: '4px',
    transition: 'background-color 0.2s ease, opacity 0.2s ease',
  },
  dashboardBtn: {
    backgroundColor: 'rgba(255, 255, 255, 0.15)',
    fontWeight: '600',
    border: '1px solid rgba(255, 255, 255, 0.3)',
  },
};