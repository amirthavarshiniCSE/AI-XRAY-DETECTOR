import SelectField from '../ui/SelectField';

export default function PatientSelect({ patients, value, onChange, placeholder = 'Select a patient…', ...props }) {
  const known = patients.some((p) => p.patient_id === value);
  return (
    <SelectField label="Patient" placeholder={placeholder} value={known ? value : ''}
      options={patients.map((p) => [p.patient_id, `${p.patient_id} — ${p.name}`])}
      onChange={(e) => onChange(e.target.value)} {...props} />
  );
}
