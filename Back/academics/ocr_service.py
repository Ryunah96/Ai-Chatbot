import base64
import requests
import json
from typing import List, Dict, Optional
from datetime import datetime
import re

# GMS API 설정 (Gemini 2.5 Flash)
GMS_KEY = "S14P02BB07-5982fd55-0703-4657-81e8-4520fcd608d6"
GMS_BASE_URL = "https://gms.ssafy.io/gmsapi/generativelanguage.googleapis.com/v1beta"

class AttendanceOCRService:
    """
    출결 캘린더 이미지를 OCR로 파싱하여 출결 데이터 추출
    GMS Gemini 2.5 Flash Vision API 사용
    """
    
    def __init__(self):
        self.api_key = GMS_KEY
        self.base_url = GMS_BASE_URL
        self.model = "gemini-2.5-flash"
    
    def encode_image(self, image_file) -> str:
        """이미지를 base64로 인코딩"""
        try:
            image_data = image_file.read()
            return base64.b64encode(image_data).decode('utf-8')
        except Exception as e:
            print(f"이미지 인코딩 실패: {e}")
            raise
    
    def extract_attendance_data(self, image_file, month: Optional[str] = None) -> Dict:
        """
        출결 캘린더 이미지에서 데이터 추출
        
        Args:
            image_file: 업로드된 이미지 파일
            month: 선택적 월 정보 (예: "2025-07")
        
        Returns:
            {
                "success": bool,
                "records": List[Dict],
                "errors": List[str]
            }
        """
        try:
            # 1. 이미지 인코딩
            base64_image = self.encode_image(image_file)
            
            # 2. 이미지 타입 확인
            image_type = self._get_image_type(image_file)
            
            # 3. Claude Vision API 호출
            prompt = self._build_prompt(month)
            response = self._call_claude_vision(base64_image, image_type, prompt)
            
            # 4. 응답 파싱
            parsed_data = self._parse_response(response)
            
            return {
                "success": True,
                "records": parsed_data.get("records", []),
                "errors": parsed_data.get("errors", [])
            }
            
        except Exception as e:
            print(f"OCR 처리 실패: {e}")
            return {
                "success": False,
                "records": [],
                "errors": [str(e)]
            }
    
    def _get_image_type(self, image_file) -> str:
        """이미지 파일 타입 확인"""
        filename = image_file.name.lower()
        if filename.endswith('.png'):
            return 'image/png'
        elif filename.endswith(('.jpg', '.jpeg')):
            return 'image/jpeg'
        else:
            return 'image/png'  # 기본값
    
    def _build_prompt(self, month: Optional[str] = None) -> str:
        """Gemini에게 전달할 프롬프트 생성 - 공간적 좌표 인식 강화"""
        month_info = f"(월 정보: {month})" if month else ""
        
        return f"""SSAFY 출결 캘린더 OCR 분석 {month_info}

🎯 **미션**: 달력 이미지에서 각 날짜의 출결 데이터를 **공간적 위치를 정확히 파악하여** 추출하세요.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📍 **STEP 1: 공간적 스캔 방법론 (절대 규칙)**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**스캔 순서**:
1. **달력 그리드 구조 파악**: 달력이 몇 주로 구성되어 있는지 확인 (보통 4~6주)
2. **날짜 순차 스캔**: 1일부터 시작하여 말일까지 **순서대로** 스캔
3. **각 날짜 칸의 경계(Bounding Box) 인식**: 
   - 날짜 숫자(1, 2, 3...)를 먼저 찾습니다
   - 그 숫자가 포함된 **사각형 칸의 경계**를 명확히 인식합니다
   - **그 칸 안에만 있는 내용**을 읽습니다
4. **절대 금지**: 인접한 칸의 내용을 현재 칸으로 가져오지 마세요

**공간적 좌표 인식 원칙**:
```
예시) 21일에 "공가" 배지가 있는 경우:

┌────────┬────────┬────────┐
│   20   │   21   │   22   │  ← 날짜 숫자를 먼저 찾기
│        │  공가  │        │  ← 각 칸 안의 배지 확인
│ 08:30  │        │ 08:30  │  ← 각 칸 안의 시간 확인
│ 18:00  │        │ 18:00  │
└────────┴────────┴────────┘

올바른 결과:
- 20일: 입실 08:30, 퇴실 18:00, 출석
- 21일: 공가 (시간 없음)
- 22일: 입실 08:30, 퇴실 18:00, 출석

❌ 잘못된 결과 (날짜 밀림):
- 20일: 입실 08:30, 퇴실 18:00, 출석
- 21일: 입실 08:30, 퇴실 18:00, 출석 (← 22일 데이터를 잘못 가져옴!)
- 22일: 공가 (← 21일 배지를 잘못 가져옴!)
```

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🏷️ **STEP 2: 배지 인식 규칙 (모든 종류 포함)**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**인식해야 할 모든 배지 종류** (색상과 무관하게):
- "공가" (주황색/노란색 배지, 시간 없음)
- "결석", "일일결석", "만일결석" (빨간색 배지)
- "인정결석", "안전결석" (노란색 배지)
- "지각", "임의지각" (회색/파란색 배지)
- "조퇴", "임의조퇴", "인정조퇴" (회색 배지)
- 기타 모든 텍스트 배지

**배지 우선 원칙**:
- 배지가 있으면 **배지 텍스트를 그대로 추출**하세요
- 시간이 없어도 괜찮습니다 (특히 공가, 결석 등)
- JSON의 status 필드에 **보이는 텍스트 그대로** 적으세요

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⏰ **STEP 3: 시간 기반 상태 판단 (배지가 없을 때만)**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

배지가 없고 시간만 있는 경우:
- 입실 > 09:00 → "지각"
- 입실 08:30~09:00 & 퇴실 ≥ 18:00 → "출석"
- 입실은 있지만 퇴실이 일찍 (< 18:00) → "조퇴"
- 시간이 "00:00"이거나 둘 다 없음 → 해당 날짜 제외

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📋 **STEP 4: 추출 규칙**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**포함할 날짜**:
✅ 입실/퇴실 시간이 있는 날
✅ 배지가 있는 날 (시간 없어도 OK)
✅ 주중 날짜만 (월~금)

**제외할 날짜**:
❌ 시간도 없고 배지도 없는 완전히 빈 날
❌ 주말 (토, 일)

**데이터 형식**:
- 날짜: "YYYY-MM-DD" (예: "2025-10-21")
- 시간: "HH:MM" (예: "08:43", 없으면 빈 문자열 "")
- 상태: 배지 텍스트 그대로 또는 시간 기반 판단 결과

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📤 **출력 형식 (JSON만 반환)**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{{
  "records": [
    {{"date": "2025-08-01", "check_in": "08:34", "check_out": "18:00", "status": "출석"}},
    {{"date": "2025-08-22", "check_in": "", "check_out": "", "status": "공가"}},
    {{"date": "2025-10-21", "check_in": "", "check_out": "", "status": "공가"}},
    {{"date": "2025-11-30", "check_in": "", "check_out": "", "status": "일일결석"}}
  ]
}}

⚠️ **최종 체크리스트**:
□ 각 날짜 칸의 경계를 정확히 인식했는가?
□ 날짜 숫자를 먼저 찾고 그 칸 안의 내용만 읽었는가?
□ 인접 칸의 데이터를 잘못 가져오지 않았는가?
□ 모든 배지를 빠짐없이 인식했는가?
□ 주말을 제외했는가?

JSON만 반환하세요. 설명 없이 순수 JSON만 출력하세요."""
    
    def _call_claude_vision(self, base64_image: str, image_type: str, prompt: str) -> str:
        """Gemini Vision API 호출"""
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.api_key
        }
        
        # Gemini API 요청 형식
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "inline_data": {
                                "mime_type": image_type,
                                "data": base64_image
                            }
                        },
                        {
                            "text": prompt
                        }
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0.1,
                "maxOutputTokens": 8192
            }
        }
        
        try:
            # Gemini API 엔드포인트 (key를 쿼리 파라미터로 전달)
            url = f"{self.base_url}/models/{self.model}:generateContent?key={self.api_key}"
            
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=60
            )
            
            if response.status_code != 200:
                error_msg = f"Gemini API 오류: {response.status_code} - {response.text}"
                print(error_msg)
                raise Exception(error_msg)
            
            result = response.json()
            
            # Gemini 응답 구조: candidates[0].content.parts[0].text
            candidates = result.get('candidates', [])
            if candidates and len(candidates) > 0:
                content = candidates[0].get('content', {})
                parts = content.get('parts', [])
                if parts and len(parts) > 0:
                    return parts[0].get('text', '')
            
            raise Exception("Gemini API 응답이 비어있습니다.")
                
        except requests.exceptions.Timeout:
            raise Exception("Gemini API 요청 시간 초과 (60초)")
        except Exception as e:
            print(f"Gemini API 호출 실패: {e}")
            raise
    
    def _parse_response(self, response_text: str) -> Dict:
        """Claude 응답을 파싱하여 출결 데이터 추출"""
        try:
            # JSON 블록 추출 (```json ... ``` 형식 처리)
            json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
            if json_match:
                json_text = json_match.group(1)
            else:
                # JSON 블록이 없으면 전체 텍스트를 JSON으로 파싱 시도
                json_text = response_text.strip()
            
            # JSON 파싱
            data = json.loads(json_text)
            
            # 데이터 검증 및 정제
            records = data.get('records', [])
            validated_records = []
            errors = []
            
            for record in records:
                try:
                    validated_record = self._validate_record(record)
                    validated_records.append(validated_record)
                except Exception as e:
                    errors.append(f"레코드 검증 실패: {record} - {str(e)}")
            
            return {
                "records": validated_records,
                "errors": errors
            }
            
        except json.JSONDecodeError as e:
            print(f"JSON 파싱 실패: {e}")
            print(f"응답 텍스트: {response_text}")
            return {
                "records": [],
                "errors": [f"JSON 파싱 실패: {str(e)}"]
            }
        except Exception as e:
            print(f"응답 파싱 실패: {e}")
            return {
                "records": [],
                "errors": [str(e)]
            }
    

    def _validate_record(self, record: Dict) -> Dict:
        """출결 레코드 검증 및 정제"""
        # 필수 필드 확인
        required_fields = ['date', 'status']
        for field in required_fields:
            if field not in record:
                raise ValueError(f"필수 필드 누락: {field}")
        
        # 날짜 형식 검증 (YYYY-MM-DD)
        date_str = record['date']
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            raise ValueError(f"잘못된 날짜 형식: {date_str}")
        
        # 시간 형식 검증 (HH:MM)
        for time_field in ['check_in', 'check_out']:
            if time_field in record and record[time_field]:
                time_str = record[time_field]
                if not re.match(r'^\d{2}:\d{2}$', time_str):
                    raise ValueError(f"잘못된 시간 형식: {time_str}")
        
        # 상태 매핑 및 검증 - 모든 배지 종류 지원
        status_map = {
            # 결석 관련
            '공가': '인정결석',
            '일일결석': '결석',
            '만일결석': '결석',
            '임의결석': '결석',
            '안전결석': '인정결석',
            # 지각 관련
            '임의지각': '지각',
            # 조퇴 관련
            '임의조퇴': '조퇴',
            '인정조퇴': '조퇴'
        }
        
        raw_status = record['status']
        # 매핑 테이블에 있으면 변환, 없으면 그대로 사용
        final_status = status_map.get(raw_status, raw_status)
        
        valid_statuses = ['출석', '지각', '조퇴', '결석', '인정결석']
        if final_status not in valid_statuses:
            # 알 수 없는 배지면 로그 남기고 기본값 사용
            print(f"⚠️  알 수 없는 상태: {raw_status} -> 기본값 '결석' 사용")
            final_status = '결석'
        
        # 정제된 레코드 반환
        return {
            'date': date_str,
            'status': final_status,
            'check_in': record.get('check_in', ''),
            'check_out': record.get('check_out', ''),
            'reason': record.get('reason', '')
        }

# 싱글톤 인스턴스
ocr_service = AttendanceOCRService()
