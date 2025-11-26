import { useState } from 'react';
import { Plus, Search, AlertCircle, CheckCircle } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './ui/table';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { Badge } from './ui/badge';

interface AttendanceRecord {
  id: number;
  studentId: string;
  name: string;
  date: string;
  status: '출석' | '지각' | '조퇴' | '결석';
  reason?: string;
}

interface UserInfo {
  studentId: string;
  name: string;
  region: string;
  class: string;
  birthdate: string;
  phone: string;
  email: string;
}

interface AttendancePageProps {
  userInfo: UserInfo;
}

export default function AttendancePage({ userInfo }: AttendancePageProps) {
  const [searchTerm, setSearchTerm] = useState('');
  
  // localStorage에서 출결 기록 불러오기
  const loadRecords = (): AttendanceRecord[] => {
    const savedRecords = localStorage.getItem(`attendance_${userInfo.studentId}`);
    if (savedRecords) {
      return JSON.parse(savedRecords);
    }
    // 초기 데이터 생성 및 저장
    const initialRecords = [
      { id: 1, studentId: userInfo.studentId, name: userInfo.name, date: '2025-11-14', status: '출석' },
      { id: 2, studentId: userInfo.studentId, name: userInfo.name, date: '2025-11-13', status: '출석' },
      { id: 3, studentId: userInfo.studentId, name: userInfo.name, date: '2025-11-12', status: '지각', reason: '교통 체증' },
    ];
    localStorage.setItem(`attendance_${userInfo.studentId}`, JSON.stringify(initialRecords));
    return initialRecords;
  };
  
  const [records, setRecords] = useState<AttendanceRecord[]>(loadRecords());

  const [newRecord, setNewRecord] = useState({
    date: new Date().toISOString().split('T')[0],
    status: '출석' as AttendanceRecord['status'],
    reason: '',
  });

  const handleAddRecord = () => {
    const record: AttendanceRecord = {
      id: records.length + 1,
      studentId: userInfo.studentId,
      name: userInfo.name,
      date: newRecord.date,
      status: newRecord.status,
      reason: newRecord.reason || undefined,
    };
    const updatedRecords = [record, ...records];
    setRecords(updatedRecords);
    // localStorage에 저장
    localStorage.setItem(`attendance_${userInfo.studentId}`, JSON.stringify(updatedRecords));
    setNewRecord({
      date: new Date().toISOString().split('T')[0],
      status: '출석',
      reason: '',
    });
  };

  const getStatusBadge = (status: string) => {
    const variants: Record<string, string> = {
      '출석': 'bg-green-100 text-green-800',
      '지각': 'bg-yellow-100 text-yellow-800',
      '조퇴': 'bg-orange-100 text-orange-800',
      '결석': 'bg-red-100 text-red-800',
    };
    return <Badge className={variants[status] || ''}>{status}</Badge>;
  };

  const filteredRecords = records.filter(
    (record) =>
      record.date.includes(searchTerm) ||
      record.status.includes(searchTerm) ||
      (record.reason && record.reason.includes(searchTerm))
  );

  const attendanceStats = {
    출석: records.filter((r) => r.status === '출석').length,
    지각: records.filter((r) => r.status === '지각').length,
    조퇴: records.filter((r) => r.status === '조퇴').length,
    결석: records.filter((r) => r.status === '결석').length,
  };

  const hasViolation = attendanceStats.지각 + attendanceStats.조퇴 + attendanceStats.결석 >= 3;

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-white p-6">
      <div className="max-w-6xl mx-auto">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl text-blue-600">출결관리</h1>
          <Dialog>
            <DialogTrigger asChild>
              <Button className="bg-blue-600 hover:bg-blue-700">
                <Plus className="w-4 h-4 mr-2" />
                출결 작성
              </Button>
            </DialogTrigger>
            <DialogContent>
              <DialogHeader>
                <DialogTitle>출결 작성</DialogTitle>
                <DialogDescription>오늘의 출결 상태를 기록하세요</DialogDescription>
              </DialogHeader>
              <div className="space-y-4 mt-4">
                <div className="space-y-2">
                  <Label>날짜</Label>
                  <Input
                    type="date"
                    value={newRecord.date}
                    onChange={(e) => setNewRecord({ ...newRecord, date: e.target.value })}
                  />
                </div>
                <div className="space-y-2">
                  <Label>출결 상태</Label>
                  <Select
                    value={newRecord.status}
                    onValueChange={(value: AttendanceRecord['status']) =>
                      setNewRecord({ ...newRecord, status: value })
                    }
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="출석">출석</SelectItem>
                      <SelectItem value="지각">지각</SelectItem>
                      <SelectItem value="조퇴">조퇴</SelectItem>
                      <SelectItem value="결석">결석</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                {newRecord.status !== '출석' && (
                  <div className="space-y-2">
                    <Label>사유</Label>
                    <Input
                      placeholder="사유를 입력하세요"
                      value={newRecord.reason}
                      onChange={(e) => setNewRecord({ ...newRecord, reason: e.target.value })}
                    />
                  </div>
                )}
                <Button
                  className="w-full bg-blue-600 hover:bg-blue-700"
                  onClick={handleAddRecord}
                >
                  저장
                </Button>
              </div>
            </DialogContent>
          </Dialog>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">출석</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-2xl text-green-600">{attendanceStats.출석}일</p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">지각</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-2xl text-yellow-600">{attendanceStats.지각}일</p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">조퇴</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-2xl text-orange-600">{attendanceStats.조퇴}일</p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">결석</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-2xl text-red-600">{attendanceStats.결석}일</p>
            </CardContent>
          </Card>
        </div>

        <Card className="mb-6">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              {hasViolation ? (
                <AlertCircle className="w-5 h-5 text-red-600" />
              ) : (
                <CheckCircle className="w-5 h-5 text-green-600" />
              )}
              근태 위반 여부
            </CardTitle>
          </CardHeader>
          <CardContent>
            {hasViolation ? (
              <p className="text-red-600">
                경고: 지각/조퇴/결석 누적 {attendanceStats.지각 + attendanceStats.조퇴 + attendanceStats.결석}회로 
                근태 위반 기준에 해당합니다.
              </p>
            ) : (
              <p className="text-green-600">양호: 현재 근태 위반 사항이 없습니다.</p>
            )}
            <div className="mt-4 p-4 bg-blue-50 rounded-lg">
              <h4 className="font-medium mb-2">출결 규정</h4>
              <ul className="text-sm space-y-1 text-gray-700">
                <li>• 지각 3회 = 결석 1회</li>
                <li>• 조퇴 3회 = 결석 1회</li>
                <li>• 결석 5회 이상 시 교육 제외</li>
                <li>• 무단 결석 시 즉시 교육 제외</li>
              </ul>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>출결 기록</CardTitle>
            <CardDescription>학번: {userInfo.studentId} | 이름: {userInfo.name}</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="mb-4">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                <Input
                  placeholder="날짜, 상태, 사유로 검색..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>날짜</TableHead>
                    <TableHead>학번</TableHead>
                    <TableHead>이름</TableHead>
                    <TableHead>상태</TableHead>
                    <TableHead>사유</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredRecords.map((record) => (
                    <TableRow key={record.id}>
                      <TableCell>{record.date}</TableCell>
                      <TableCell>{record.studentId}</TableCell>
                      <TableCell>{record.name}</TableCell>
                      <TableCell>{getStatusBadge(record.status)}</TableCell>
                      <TableCell>{record.reason || '-'}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}