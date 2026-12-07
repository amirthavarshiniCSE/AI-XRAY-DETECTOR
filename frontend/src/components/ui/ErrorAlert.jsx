import Alert from './Alert';

export default function ErrorAlert({ error }) {
  if (!error) return null;
  return (
    <Alert>
      {error.message}
      {error.details?.length > 0 && (
        <ul>
          {error.details.map((d, i) => (
            <li key={i}>{d.field ? `${d.field.replaceAll('_', ' ')}: ` : ''}{d.message}</li>
          ))}
        </ul>
      )}
    </Alert>
  );
}
