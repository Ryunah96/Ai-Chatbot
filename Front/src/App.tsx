import { useState } from 'react';
import LoginPage from './components/LoginPage';
import RegisterPage from './components/RegisterPage';
import MainLayout from './components/MainLayout';

export interface UserInfo {
  studentId: string;
  name: string;
  region: string;
  class: string;
  birthdate: string;
  phone: string;
  email: string;
}

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [showRegister, setShowRegister] = useState(false);
  const [userInfo, setUserInfo] = useState<UserInfo | null>(null);

  const handleLogin = (email: string) => {
    // 실제로는 서버에서 사용자 정보를 가져와야 하지만, 
    // 여기서는 localStorage에서 가져옵니다
    const savedUsers = localStorage.getItem('ssafy_users');
    if (savedUsers) {
      const users = JSON.parse(savedUsers);
      const user = users.find((u: any) => u.email === email);
      if (user) {
        setUserInfo(user);
      }
    }
    setIsAuthenticated(true);
  };

  const handleRegister = (userData: UserInfo) => {
    // localStorage에 사용자 정보 저장
    const savedUsers = localStorage.getItem('ssafy_users');
    const users = savedUsers ? JSON.parse(savedUsers) : [];
    users.push(userData);
    localStorage.setItem('ssafy_users', JSON.stringify(users));
    
    setUserInfo(userData);
    setIsAuthenticated(true);
  };

  const handleLogout = () => {
    setIsAuthenticated(false);
    setShowRegister(false);
    setUserInfo(null);
  };

  if (!isAuthenticated) {
    if (showRegister) {
      return <RegisterPage onBack={() => setShowRegister(false)} onRegister={handleRegister} />;
    }
    return <LoginPage onLogin={handleLogin} onShowRegister={() => setShowRegister(true)} />;
  }

  return <MainLayout onLogout={handleLogout} userInfo={userInfo} />;
}
