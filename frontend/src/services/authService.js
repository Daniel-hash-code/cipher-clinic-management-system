import api from './api';

export const login = async (username, password) => {
  const response = await api.post('token/', {
    username,
    password,
  });

  localStorage.setItem('accessToken', response.data.access);
  localStorage.setItem('refreshToken', response.data.refresh);

  return response.data;
};

export const logout = () => {
  localStorage.removeItem('accessToken');
  localStorage.removeItem('refreshToken');
};
