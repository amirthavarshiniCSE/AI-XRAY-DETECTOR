import { Link } from 'react-router-dom';

export default function PatientTable({ patients, onEdit, onDelete }) {
  return (
    <div className="table-wrap">
      <table>
        <thead><tr><th>ID</th><th>Name</th><th>Age</th><th>Exam date</th><th>Actions</th></tr></thead>
        <tbody>
          {patients.map((p) => (
            <tr key={p.patient_id}>
              <td>{p.patient_id}</td><td>{p.name}</td><td>{p.age}</td><td>{p.examination_date}</td>
              <td className="actions">
                <Link to={`/upload?patient=${p.patient_id}`}>Analyse</Link>
                <Link to={`/history?patient=${p.patient_id}`}>History</Link>
                <button className="link" onClick={() => onEdit(p)}>Edit</button>
                <button className="link danger" onClick={() => onDelete(p)}>Delete</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
