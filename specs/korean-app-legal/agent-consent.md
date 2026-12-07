# 서브에이전트 지침 C: 가입 화면 동의 문구 한/영 작성

## 먼저 읽을 것
- specs/korean-app-legal/spec.md (4항 가입 화면 동의 UI)
- privacy-policy.ko.md / .en.md, terms.ko.md / .en.md (조항 번호·제목 참조)

## 수정 범위 (이 외 파일 수정 금지, git 커밋 금지)
- 생성: specs/korean-app-legal/consent-copy.md 한 개

## 내용
- 필수 체크박스 3개(이용약관 / 개인정보 수집·이용 / 만 14세 이상)의 한국어·영어 문구, 링크 텍스트
- 구글 로그인 최초 가입 시 동일 화면 문구
- 마이크 권한 사전 안내 문구(ko/en): 발음 평가·음성 인식 목적, 녹음 저장 안 함, 거부 시 해당 기능 제한
- 구독 결제 전 고지 문구(ko/en): 자동 갱신, 해지 방법, Polar 결제 (약관 6·7조와 일치)
- 다국어 리소스용 키 이름 표(예: consent.terms, consent.privacy)
- 광고 수신 동의 없음. 플레이스홀더 `[SERVICE_NAME]` 등은 그대로 유지
- 분량 1쪽 내외
