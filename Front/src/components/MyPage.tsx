import { useState } from 'react';
import { User, Mail, Phone, Calendar, MapPin, School } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { Label } from './ui/label';
import { Input } from './ui/input';
import { Button } from './ui/button';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';

interface UserInfo {
  studentId: string;
  name: string;
  region: string;
  class: string;
  birthdate: string;
  phone: string;
  email: string;
}

interface MyPageProps {
  userInfo: UserInfo;
}

export default function MyPage({ userInfo }: MyPageProps) {
  const [isEditing, setIsEditing] = useState(false);
  const [userData, setUserData] = useState(userInfo);

  const handleSave = () => {
    setIsEditing(false);
    // localStorage 업데이트
    const savedUsers = localStorage.getItem('ssafy_users');
    if (savedUsers) {
      const users = JSON.parse(savedUsers);
      const updatedUsers = users.map((u: UserInfo) => 
        u.email === userData.email ? userData : u
      );
      localStorage.setItem('ssafy_users', JSON.stringify(updatedUsers));
    }
    alert('정보가 저장되었습니다.');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-white p-6">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl mb-6 text-blue-600">마이페이지</h1>

        <Card className="mb-6">
          <CardHeader className="bg-blue-600 text-white">
            <div className="flex items-center gap-4">
              <div className="w-20 h-20 bg-white rounded-full flex items-center justify-center">
                <User className="w-10 h-10 text-blue-600" />
              </div>
              <div>
                <CardTitle className="text-2xl text-white">{userData.name}</CardTitle>
                <CardDescription className="text-blue-100">
                  학번: {userData.studentId}
                </CardDescription>
              </div>
            </div>
          </CardHeader>
          <CardContent className="mt-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-2">
                <Label htmlFor="studentId" className="flex items-center gap-2">
                  <School className="w-4 h-4 text-blue-600" />
                  학번
                </Label>
                <Input
                  id="studentId"
                  value={userData.studentId}
                  disabled
                  className="bg-gray-50"
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="name" className="flex items-center gap-2">
                  <User className="w-4 h-4 text-blue-600" />
                  이름
                </Label>
                <Input
                  id="name"
                  value={userData.name}
                  onChange={(e) => setUserData({ ...userData, name: e.target.value })}
                  disabled={!isEditing}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="region" className="flex items-center gap-2">
                  <MapPin className="w-4 h-4 text-blue-600" />
                  지역
                </Label>
                {isEditing ? (
                  <Select
                    value={userData.region}
                    onValueChange={(value) => setUserData({ ...userData, region: value })}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="서울">서울</SelectItem>
                      <SelectItem value="대전">대전</SelectItem>
                      <SelectItem value="광주">광주</SelectItem>
                      <SelectItem value="구미">구미</SelectItem>
                      <SelectItem value="부울경">부울경</SelectItem>
                    </SelectContent>
                  </Select>
                ) : (
                  <Input id="region" value={userData.region} disabled />
                )}
              </div>

              <div className="space-y-2">
                <Label htmlFor="class" className="flex items-center gap-2">
                  <School className="w-4 h-4 text-blue-600" />
                  반
                </Label>
                <Input
                  id="class"
                  value={userData.class}
                  onChange={(e) => setUserData({ ...userData, class: e.target.value })}
                  disabled={!isEditing}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="birthdate" className="flex items-center gap-2">
                  <Calendar className="w-4 h-4 text-blue-600" />
                  생년월일
                </Label>
                <Input
                  id="birthdate"
                  type="date"
                  value={userData.birthdate}
                  onChange={(e) => setUserData({ ...userData, birthdate: e.target.value })}
                  disabled={!isEditing}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="phone" className="flex items-center gap-2">
                  <Phone className="w-4 h-4 text-blue-600" />
                  핸드폰 번호
                </Label>
                <Input
                  id="phone"
                  value={userData.phone}
                  onChange={(e) => setUserData({ ...userData, phone: e.target.value })}
                  disabled={!isEditing}
                />
              </div>

              <div className="space-y-2 md:col-span-2">
                <Label htmlFor="email" className="flex items-center gap-2">
                  <Mail className="w-4 h-4 text-blue-600" />
                  이메일
                </Label>
                <Input
                  id="email"
                  type="email"
                  value={userData.email}
                  onChange={(e) => setUserData({ ...userData, email: e.target.value })}
                  disabled={!isEditing}
                />
              </div>
            </div>

            <div className="flex gap-2 mt-6">
              {isEditing ? (
                <>
                  <Button
                    variant="outline"
                    className="flex-1"
                    onClick={() => setIsEditing(false)}
                  >
                    취소
                  </Button>
                  <Button
                    className="flex-1 bg-blue-600 hover:bg-blue-700"
                    onClick={handleSave}
                  >
                    저장
                  </Button>
                </>
              ) : (
                <Button
                  className="w-full bg-blue-600 hover:bg-blue-700"
                  onClick={() => setIsEditing(true)}
                >
                  수정하기
                </Button>
              )}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
