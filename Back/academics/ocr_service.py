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
        """Claude에게 전달할 프롬프트 생성"""
        month_info = f"(월 정보: {month})" if month else ""
        
        return f"""SSAFY 출결 캘린더 OCR 분석 {month_info}

🚨 **핵심 규칙 (매우 중요)**:
1. 입실/퇴실 시간이 있는 모든 날짜 추출
2. **색상 배지(주황/노란/빨강)가 있는 날짜는 절대 놓치지 마세요!**
3. **빈 날짜(시간 없음, 배지 없음, 회색 배경 등)는 절대 추출하지 마세요.**
   - 공휴일(예: 8/15 광복절), 주말 등 수업이 없는 날은 제외해야 합니다.
   - 이런 날들은 JSON `records` 배열에 포함되지 않아야 수업일수 계산이 정확해집니다.

**스캔 순서**: 각 셀마다 ① 색상 배지 확인 → ② 날짜/시간 확인 → ③ 해당되면 추출

**출결 상태 판단 (우선순위)**:
[1순위] 특수 배지:
- "공가" → "인정결석"
- "임의결석" → "결석"  
- "임의조퇴" → "조퇴"
- "인정조퇴" → "인정결석"

[2순위] 퇴실 < 18:00 → "조퇴"
[3순위] 입실 > 09:00 → "지각"
[4순위] 입실 08:30~09:00 & 퇴실 ≥ 18:00 → "출석"

**JSON 형식**:
{{
  "records": [
    {{"date": "2025-08-01", "check_in": "08:34", "check_out": "18:00", "status": "출석"}},
    ...
  ]
}}

**주의**: 시간이 없거나 배지가 없는 날(예: 8/15)은 절대 목록에 넣지 마세요. JSON만 반환."""
    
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
        
        # 상태 검증
        valid_statuses = ['출석', '지각', '조퇴', '결석', '인정결석']
        if record['status'] not in valid_statuses:
            raise ValueError(f"잘못된 상태: {record['status']}")
        
        # 정제된 레코드 반환
        return {
            'date': date_str,
            'status': record['status'],
            'check_in': record.get('check_in', ''),
            'check_out': record.get('check_out', ''),
            'reason': record.get('reason', '')
        }

# 싱글톤 인스턴스
ocr_service = AttendanceOCRService()
