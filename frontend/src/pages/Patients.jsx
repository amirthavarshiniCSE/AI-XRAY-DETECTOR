import { useState } from 'react';
import { patientsApi } from '../api';
import PatientForm from '../components/patients/PatientForm';
import PatientTable from '../components/patients/PatientTable';
import ConfirmDialog from '../components/ui/ConfirmDialog';
import ErrorAlert from '../components/ui/ErrorAlert';
import Field from '../components/ui/Field';
import Pagination from '../components/ui/Pagination';
import Spinner from '../components/ui/Spinner';
import { useToast } from '../context/Toast';
import { useDebounce } from '../hooks/useDebounce';
import { useLoad } from '../hooks/useLoad';

export default function Patients() {
  const toast = useToast();
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const text = useDebounce(search);
  const list = useLoad(() => patientsApi.search({ search: text, page, page_size: 20 }), [text, page]);
  const [editing, setEditing] = useState(null);
  const [deleting, setDeleting] = useState(null);
  const [error, setError] = useState(null);

  const save = async ({ patient_id, ...fields }) => {
    if (editing) await patientsApi.update(editing.patient_id, fields);
    else await patientsApi.create({ patient_id, ...fields });
    toast(editing ? 'Patient updated.' : 'Patient saved.');
    setEditing(null);
    list.reload();
  };

  const remove = async () => {
    const target = deleting;
    setDeleting(null);
    setError(null);
    try {
      await patientsApi.remove(target.patient_id);
      toast('Patient and associated files deleted.');
      if (editing?.patient_id === target.patient_id) setEditing(null);
      list.reload();
    } catch (e) {
      setError(e);
    }
  };

  return (
    <>
      <h1>Patient details</h1>
      <ErrorAlert error={error || list.error} />
      <PatientForm patient={editing} onSave={save} onCancel={() => setEditing(null)} />
      <h2>Your patients</h2>
      <div className="filter">
        <Field label="Search by name or ID" type="search" maxLength={100} value={search}
          onChange={(e) => { setSearch(e.target.value); setPage(1); }} />
      </div>
      {!list.data ? (list.loading && <Spinner />) : list.data.items.length ? (
        <PatientTable patients={list.data.items} onDelete={setDeleting}
          onEdit={(p) => { setEditing(p); window.scrollTo(0, 0); }} />
      ) : <p>{text ? 'No matching patients.' : 'No patients yet.'}</p>}
      <Pagination data={list.data} onChange={setPage} />
      <ConfirmDialog open={Boolean(deleting)} title="Delete patient?"
        message={`This permanently deletes ${deleting?.name} with all their X-rays and reports.`}
        onCancel={() => setDeleting(null)} onConfirm={remove} />
    </>
  );
}
