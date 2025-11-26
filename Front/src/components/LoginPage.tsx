import { useState } from 'react';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';

interface LoginPageProps {
  onLogin: (email: string) => void;
  onShowRegister: () => void;
}

export default function LoginPage({ onLogin, onShowRegister }: LoginPageProps) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    // 간단한 검증 (실제로는 서버에서 확인)
    const savedUsers = localStorage.getItem('ssafy_users');
    if (savedUsers) {
      const users = JSON.parse(savedUsers);
      const user = users.find((u: any) => u.email === email);
      if (user) {
        onLogin(email);
      } else {
        alert('등록되지 않은 이메일입니다.');
      }
    } else {
      alert('등록된 사용자가 없습니다. 회원가입을 먼저 해주세요.');
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-blue-100">
      <Card className="w-full max-w-md mx-4">
        <CardHeader className="space-y-1 text-center">
          <div className="flex justify-center mb-4">
            <div className="w-16 h-16 bg-blue-600 rounded-full flex items-center justify-center">
              <span className="text-white text-2xl">S</span>
            </div>
          </div>
          <CardTitle className="text-2xl">SSAFY AI 챗봇 비서</CardTitle>
          <CardDescription>싸피 교육생 전용 통합 관리 시스템</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="email">이메일</Label>
              <Input
                id="email"
                type="email"
                placeholder="your@email.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="password">비밀번호</Label>
              <Input
                id="password"
                type="password"
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>
            <Button type="submit" className="w-full bg-blue-600 hover:bg-blue-700">
              로그인
            </Button>
            <Button
              type="button"
              variant="outline"
              className="w-full"
              onClick={onShowRegister}
            >
              회원가입
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
