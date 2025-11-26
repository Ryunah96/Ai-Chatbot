import { useState } from 'react';
import { Search, Plus, TrendingUp, TrendingDown } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './ui/table';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { Badge } from './ui/badge';

interface EvaluationRecord {
  id: number;
  studentId: string;
  name: string;
  type: string;
  subject: string;
  score: number;
  maxScore: number;
  result: '합격' | '불합격';
  date: string;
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

interface EvaluationPageProps {
  userInfo: UserInfo;
}

export default function EvaluationPage({ userInfo }: EvaluationPageProps) {
  const [searchTerm, setSearchTerm] = useState('');
  
  // localStorage에서 평가 기록 불러오기
  const loadRecords = (): EvaluationRecord[] => {
    const savedRecords = localStorage.getItem(`evaluation_${userInfo.studentId}`);
    if (savedRecords) {
      return JSON.parse(savedRecords);
    }
    // 초기 데이터 생성 및 저장
    const initialRecords = [
      { id: 1, studentId: userInfo.studentId, name: userInfo.name, type: '실기평가', subject: 'Java', score: 85, maxScore: 100, result: '합격', date: '2025-11-10' },
      { id: 2, studentId: userInfo.studentId, name: userInfo.name, type: '프로젝트', subject: 'Web 프로젝트', score: 90, maxScore: 100, result: '합격', date: '2025-11-05' },
      { id: 3, studentId: userInfo.studentId, name: userInfo.name, type: '필기시험', subject: 'Algorithm', score: 78, maxScore: 100, result: '합격', date: '2025-10-28' },
    ];
    localStorage.setItem(`evaluation_${userInfo.studentId}`, JSON.stringify(initialRecords));
    return initialRecords;
  };
  
  const [records, setRecords] = useState<EvaluationRecord[]>(loadRecords());

  const [newRecord, setNewRecord] = useState({
    type: '',
    subject: '',
    score: '',
    maxScore: '100',
    date: new Date().toISOString().split('T')[0],
  });

  const handleAddRecord = () => {
    const score = parseInt(newRecord.score);
    const maxScore = parseInt(newRecord.maxScore);
    const result = score >= maxScore * 0.6 ? '합격' : '불합격';

    const record: EvaluationRecord = {
      id: records.length + 1,
      studentId: userInfo.studentId,
      name: userInfo.name,
      type: newRecord.type,
      subject: newRecord.subject,
      score: score,
      maxScore: maxScore,
      result: result,
      date: newRecord.date,
    };
    const updatedRecords = [record, ...records];
    setRecords(updatedRecords);
    // localStorage에 저장
    localStorage.setItem(`evaluation_${userInfo.studentId}`, JSON.stringify(updatedRecords));
    setNewRecord({
      type: '',
      subject: '',
      score: '',
      maxScore: '100',
      date: new Date().toISOString().split('T')[0],
    });
  };

  const filteredRecords = records.filter(
    (record) =>
      record.subject.toLowerCase().includes(searchTerm.toLowerCase()) ||
      record.type.toLowerCase().includes(searchTerm.toLowerCase()) ||
      record.date.includes(searchTerm)
  );

  const averageScore = records.length > 0
    ? Math.round(records.reduce((sum, r) => sum + (r.score / r.maxScore) * 100, 0) / records.length)
    : 0;

  const passRate = records.length > 0
    ? Math.round((records.filter((r) => r.result === '합격').length / records.length) * 100)
    : 0;

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-white p-6">
      <div className="max-w-6xl mx-auto">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl text-blue-600">평가 관리</h1>
          <Dialog>
            <DialogTrigger asChild>
              <Button className="bg-blue-600 hover:bg-blue-700">
                <Plus className="w-4 h-4 mr-2" />
                평가 추가
              </Button>
            </DialogTrigger>
            <DialogContent>
              <DialogHeader>
                <DialogTitle>평가 추가</DialogTitle>
                <DialogDescription>새로운 평가 결과를 등록하세요</DialogDescription>
              </DialogHeader>
              <div className="space-y-4 mt-4">
                <div className="space-y-2">
                  <Label>평가 종류</Label>
                  <Select
                    value={newRecord.type}
                    onValueChange={(value) => setNewRecord({ ...newRecord, type: value })}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="선택하세요" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="필기시험">필기시험</SelectItem>
                      <SelectItem value="실기평가">실기평가</SelectItem>
                      <SelectItem value="프로젝트">프로젝트</SelectItem>
                      <SelectItem value="과제">과제</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label>과목</Label>
                  <Input
                    placeholder="과목명을 입력하세요"
                    value={newRecord.subject}
                    onChange={(e) => setNewRecord({ ...newRecord, subject: e.target.value })}
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>점수</Label>
                    <Input
                      type="number"
                      placeholder="0"
                      value={newRecord.score}
                      onChange={(e) => setNewRecord({ ...newRecord, score: e.target.value })}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label>만점</Label>
                    <Input
                      type="number"
                      placeholder="100"
                      value={newRecord.maxScore}
                      onChange={(e) => setNewRecord({ ...newRecord, maxScore: e.target.value })}
                    />
                  </div>
                </div>
                <div className="space-y-2">
                  <Label>날짜</Label>
                  <Input
                    type="date"
                    value={newRecord.date}
                    onChange={(e) => setNewRecord({ ...newRecord, date: e.target.value })}
                  />
                </div>
                <Button
                  className="w-full bg-blue-600 hover:bg-blue-700"
                  onClick={handleAddRecord}
                  disabled={!newRecord.type || !newRecord.subject || !newRecord.score}
                >
                  저장
                </Button>
              </div>
            </DialogContent>
          </Dialog>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">총 평가</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-2xl text-blue-600">{records.length}개</p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm flex items-center gap-2">
                평균 점수
                {averageScore >= 80 ? (
                  <TrendingUp className="w-4 h-4 text-green-600" />
                ) : (
                  <TrendingDown className="w-4 h-4 text-red-600" />
                )}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className={`text-2xl ${averageScore >= 80 ? 'text-green-600' : 'text-orange-600'}`}>
                {averageScore}점
              </p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">합격률</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-2xl text-green-600">{passRate}%</p>
            </CardContent>
          </Card>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>평가 목록</CardTitle>
            <CardDescription>학번: {userInfo.studentId} | 이름: {userInfo.name}</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="mb-4">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                <Input
                  placeholder="과목, 평가 종류, 날짜로 검색..."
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
                    <TableHead>평가 종류</TableHead>
                    <TableHead>과목</TableHead>
                    <TableHead>점수</TableHead>
                    <TableHead>결과</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredRecords.map((record) => (
                    <TableRow key={record.id}>
                      <TableCell>{record.date}</TableCell>
                      <TableCell>{record.type}</TableCell>
                      <TableCell>{record.subject}</TableCell>
                      <TableCell>
                        {record.score}/{record.maxScore} (
                        {Math.round((record.score / record.maxScore) * 100)}%)
                      </TableCell>
                      <TableCell>
                        <Badge
                          className={
                            record.result === '합격'
                              ? 'bg-green-100 text-green-800'
                              : 'bg-red-100 text-red-800'
                          }
                        >
                          {record.result}
                        </Badge>
                      </TableCell>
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