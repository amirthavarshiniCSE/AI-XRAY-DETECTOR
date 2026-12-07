import { Outlet } from 'react-router-dom';
import Footer from './Footer';
import NavBar from './NavBar';

export default function Layout() {
  return (
    <>
      <a className="skip" href="#main">Skip to content</a>
      <NavBar />
      <main id="main" className="container"><Outlet /></main>
      <Footer />
    </>
  );
}
