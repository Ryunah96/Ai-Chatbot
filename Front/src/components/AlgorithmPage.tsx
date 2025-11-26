import { useState } from 'react';
import { Search, Plus, Download, ExternalLink } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from './ui/table';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from './ui/dialog';
import { Badge } from './ui/badge';

interface AlgorithmRecord {
  id: number;
  studentId: string;
  name: string;
  problemTitle: string;
  site: string;
  language: string;
  difficulty: string;
  uploadDate: string;
  problemUrl?: string;
  solutionFile?: string;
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

interface AlgorithmPageProps {
  userInfo: UserInfo;
}

export default function AlgorithmPage({ userInfo }: AlgorithmPageProps) {
  const [searchTerm, setSearchTerm] = useState('');
  
  // localStorage에서 알고리즘 기록 불러오기
  const loadRecords = (): AlgorithmRecord[] => {
    const savedRecords = localStorage.getItem(`algorithm_${userInfo.studentId}`);
    if (savedRecords) {
      return JSON.parse(savedRecords);
    }
    // 초기 데이터 생성 및 저장
    const initialRecords = [
      {
        id: 1,
        studentId: userInfo.studentId,
        name: userInfo.name,
        problemTitle: '백준 1000번 - A+B',
        site: '백준',
        language: 'Python',
        difficulty: '브론즈5',
        uploadDate: '2025-11-14',
        problemUrl: 'https://www.acmicpc.net/problem/1000',
      },
      {
        id: 2,
        studentId: userInfo.studentId,
        name: userInfo.name,
        problemTitle: '프로그래머스 - 두 개 뽑아서 더하기',
        site: '프로그래머스',
        language: 'Java',
        difficulty: 'Level 1',
        uploadDate: '2025-11-13',
      },
      {
        id: 3,
        studentId: userInfo.studentId,
        name: userInfo.name,
        problemTitle: 'LeetCode - Two Sum',
        site: 'LeetCode',
        language: 'JavaScript',
        difficulty: 'Easy',
        uploadDate: '2025-11-12',
      },
    ];
    localStorage.setItem(`algorithm_${userInfo.studentId}`, JSON.stringify(initialRecords));
    return initialRecords;
  };
  
  const [records, setRecords] = useState<AlgorithmRecord[]>(loadRecords());

  const [newRecord, setNewRecord] = useState({
    problemTitle: '',
    site: '',
    language: '',
    difficulty: '',
    problemUrl: '',
    uploadDate: new Date().toISOString().split('T')[0],
  });

  const handleAddRecord = () => {
    const record: AlgorithmRecord = {
      id: records.length + 1,
      studentId: userInfo.studentId,
      name: userInfo.name,
      problemTitle: newRecord.problemTitle,
      site: newRecord.site,
      language: newRecord.language,
      difficulty: newRecord.difficulty,
      uploadDate: newRecord.uploadDate,
      problemUrl: newRecord.problemUrl || undefined,
    };
    const updatedRecords = [record, ...records];
    setRecords(updatedRecords);
    // localStorage에 저장
    localStorage.setItem(`algorithm_${userInfo.studentId}`, JSON.stringify(updatedRecords));
    setNewRecord({
      problemTitle: '',
      site: '',
      language: '',
      difficulty: '',
      problemUrl: '',
      uploadDate: new Date().toISOString().split('T')[0],
    });
  };

  const handleDownload = (record: AlgorithmRecord) => {
    alert(`${record.problemTitle} 풀이를 다운로드합니다.`);
  };

  const filteredRecords = records.filter(
    (record) =>
      record.problemTitle.toLowerCase().includes(searchTerm.toLowerCase()) ||
      record.site.toLowerCase().includes(searchTerm.toLowerCase()) ||
      record.language.toLowerCase().includes(searchTerm.toLowerCase()) ||
      record.difficulty.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const stats = {
    total: records.length,
    백준: records.filter((r) => r.site === '백준').length,
    프로그래머스: records.filter((r) => r.site === '프로그래머스').length,
    LeetCode: records.filter((r) => r.site === 'LeetCode').length,
  };

  const getDifficultyColor = (difficulty: string) => {
    if (difficulty.includes('브론즈') || difficulty.includes('Level 1') || difficulty === 'Easy') {
      return 'bg-amber-100 text-amber-800';
    } else if (difficulty.includes('실버') || difficulty.includes('Level 2') || difficulty === 'Medium') {
      return 'bg-gray-100 text-gray-800';
    } else if (difficulty.includes('골드') || difficulty.includes('Level 3') || difficulty === 'Hard') {
      return 'bg-yellow-100 text-yellow-800';
    } else {
      return 'bg-blue-100 text-blue-800';
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-white p-6">
      <div className="max-w-6xl mx-auto">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl text-blue-600">알고리즘 관리</h1>
          <Dialog>
            <DialogTrigger asChild>
              <Button className="bg-blue-600 hover:bg-blue-700">
                <Plus className="w-4 h-4 mr-2" />
                알고리즘 추가
              </Button>
            </DialogTrigger>
            <DialogContent>
              <DialogHeader>
                <DialogTitle>알고리즘 추가</DialogTitle>
                <DialogDescription>새로운 알고리즘 풀이를 등록하세요</DialogDescription>
              </DialogHeader>
              <div className="space-y-4 mt-4">
                <div className="space-y-2">
                  <Label>문제 제목</Label>
                  <Input
                    placeholder="예: 백준 1000번 - A+B"
                    value={newRecord.problemTitle}
                    onChange={(e) => setNewRecord({ ...newRecord, problemTitle: e.target.value })}
                  />
                </div>
                <div className="space-y-2">
                  <Label>사이트</Label>
                  <Select
                    value={newRecord.site}
                    onValueChange={(value) => setNewRecord({ ...newRecord, site: value })}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="선택하세요" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="백준">백준</SelectItem>
                      <SelectItem value="프로그래머스">프로그래머스</SelectItem>
                      <SelectItem value="LeetCode">LeetCode</SelectItem>
                      <SelectItem value="Codeforces">Codeforces</SelectItem>
                      <SelectItem value="기타">기타</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label>언어</Label>
                    <Select
                      value={newRecord.language}
                      onValueChange={(value) => setNewRecord({ ...newRecord, language: value })}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="선택하세요" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="Python">Python</SelectItem>
                        <SelectItem value="Java">Java</SelectItem>
                        <SelectItem value="JavaScript">JavaScript</SelectItem>
                        <SelectItem value="C++">C++</SelectItem>
                        <SelectItem value="C">C</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label>난이도</Label>
                    <Input
                      placeholder="예: 브론즈5, Level 1"
                      value={newRecord.difficulty}
                      onChange={(e) => setNewRecord({ ...newRecord, difficulty: e.target.value })}
                    />
                  </div>
                </div>
                <div className="space-y-2">
                  <Label>문제 URL (선택)</Label>
                  <Input
                    placeholder="https://..."
                    value={newRecord.problemUrl}
                    onChange={(e) => setNewRecord({ ...newRecord, problemUrl: e.target.value })}
                  />
                </div>
                <div className="space-y-2">
                  <Label>업로드 날짜</Label>
                  <Input
                    type="date"
                    value={newRecord.uploadDate}
                    onChange={(e) => setNewRecord({ ...newRecord, uploadDate: e.target.value })}
                  />
                </div>
                <Button
                  className="w-full bg-blue-600 hover:bg-blue-700"
                  onClick={handleAddRecord}
                  disabled={!newRecord.problemTitle || !newRecord.site || !newRecord.language}
                >
                  저장
                </Button>
              </div>
            </DialogContent>
          </Dialog>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">총 풀이</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-2xl text-blue-600">{stats.total}개</p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">백준</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-2xl text-green-600">{stats.백준}개</p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">프로그래머스</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-2xl text-purple-600">{stats.프로그래머스}개</p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">LeetCode</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-2xl text-orange-600">{stats.LeetCode}개</p>
            </CardContent>
          </Card>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>알고리즘 풀이 목록</CardTitle>
            <CardDescription>학번: {userInfo.studentId} | 이름: {userInfo.name}</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="mb-4">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                <Input
                  placeholder="문제 제목, 사이트, 언어, 난이도로 검색..."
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
                    <TableHead>업로드 날짜</TableHead>
                    <TableHead>문제 제목</TableHead>
                    <TableHead>사이트</TableHead>
                    <TableHead>언어</TableHead>
                    <TableHead>난이도</TableHead>
                    <TableHead>액션</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredRecords.map((record) => (
                    <TableRow key={record.id}>
                      <TableCell>{record.uploadDate}</TableCell>
                      <TableCell>
                        <div className="flex items-center gap-2">
                          {record.problemTitle}
                          {record.problemUrl && (
                            <a
                              href={record.problemUrl}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="text-blue-600 hover:text-blue-800"
                            >
                              <ExternalLink className="w-4 h-4" />
                            </a>
                          )}
                        </div>
                      </TableCell>
                      <TableCell>{record.site}</TableCell>
                      <TableCell>{record.language}</TableCell>
                      <TableCell>
                        <Badge className={getDifficultyColor(record.difficulty)}>
                          {record.difficulty}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => handleDownload(record)}
                        >
                          <Download className="w-4 h-4 mr-1" />
                          다운로드
                        </Button>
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