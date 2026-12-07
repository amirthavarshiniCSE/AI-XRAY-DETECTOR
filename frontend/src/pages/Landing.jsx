import { Link } from 'react-router-dom';
import { useAuth } from '../context/Auth';

const STEPS = [
  ['1. Record the patient', 'Store patient details privately under your own account.'],
  ['2. Upload a chest X-ray', 'JPG or PNG, validated before analysis.'],
  ['3. Review the AI screening', 'Category probabilities with a Grad-CAM view of what influenced them.'],
  ['4. Download the report', 'A PDF for review by a qualified clinician.'],
];

export default function Landing() {
  const { user } = useAuth();
  return (
    <>
      <section className="hero">
        <h1>AI-assisted chest X-ray screening</h1>
        <p>A deep-learning aid that highlights possible abnormalities for a clinician to review.</p>
        <Link className="button" to={user ? '/dashboard' : '/register'}>
          {user ? 'Go to dashboard' : 'Create an account'}
        </Link>
      </section>
      <section className="grid">
        {STEPS.map(([title, text]) => (
          <article className="card" key={title}>
            <h2>{title}</h2>
            <p>{text}</p>
          </article>
        ))}
      </section>
      <p className="alert warning">
        Results are AI-generated screening predictions, not confirmed diagnoses.
      </p>
    </>
  );
}
