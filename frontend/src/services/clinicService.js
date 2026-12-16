import api from './api';

export const getMyClinics = async () => {
  const response = await api.get('organizations/my-clinics/');

  return response.data;
};

export const getClinicContext = async (clinicSlug) => {
  const response = await api.get(
    `organizations/clinics/${encodeURIComponent(clinicSlug)}/context/`
  );

  return response.data;
};
