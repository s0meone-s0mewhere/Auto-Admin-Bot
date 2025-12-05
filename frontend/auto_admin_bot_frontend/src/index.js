import React, { createContext, useState, useEffect } from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import MainPage from './pages/MainPage';
import UserPage from './pages/UserPage';
import reportWebVitals from './reportWebVitals';
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { UserManaging } from './services/api/userManaging';

export const tg = window.Telegram.WebApp;

// Создаем контекст для глобального состояния
export const AppContext = createContext();

const App = () => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // Загружаем данные пользователя при монтировании
  useEffect(() => {
    const fetchUser = async () => {
      try {
        const response = await UserManaging.getUser();
        setUser(response.body);
      } catch (error) {
        console.error('Failed to fetch user:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchUser();
  }, []);

  // Показываем заглушку во время загрузки
  if (loading) {
    return <div class="position-absolute top-50 start-50 translate-middle">
        <div class="spinner-border text-primary" style={{width: "3rem", height: "3rem"}} role="status">
            <span class="visually-hidden">Loading...</span>
        </div>    
    </div>;
  }

  return (
    <AppContext.Provider value={{ user, setUser }}>
      <BrowserRouter>
        <Routes>
          <Route path='/' element={<MainPage />} />
          <Route path='/user' element={<UserPage />} />
        </Routes>
      </BrowserRouter>
    </AppContext.Provider>
  );
};

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);

reportWebVitals();