# 서브에이전트 지침 A: 개인정보처리방침 한/영 작성
## 확정 사항
- spec: specs/korean-app-legal/spec.md (반드시 먼저 읽고 따를 것)
- 결제: 웹사이트 + Polar(Merchant of Record). Polar의 결제·세금·환불 정책을 따른다고 명시. 구글 플레이 앱은 추후 추가 예정(문서에 쓰지 않음)
- 음성: 녹음 저장 안 함. 발음 평가·음성 인식 목적으로만 사용. 인식 처리 업체는 `[SPEECH_PROVIDER]`
- 빈칸 플레이스홀더: `[OPERATOR_NAME]` `[CONTACT_EMAIL]` `[SERVICE_NAME]` `[EFFECTIVE_DATE]` `[SPEECH_PROVIDER]` `[HOSTING_PROVIDER]`
- 타사 약관 문구 복사 금지. 간결한 평이한 문장. 영어본은 번역투가 아닌 자연스러운 영어.
- 한/영 조항 번호와 구조는 1:1 일치시킨다. 영어본 끝에 "한국어본 우선" 문구 포함.
- 법률 자문 아님 면책은 문서 본문에 넣지 않는다(spec에만 있음).

## 수정 범위 (이 외 파일 수정 금지)
- 생성: specs/korean-app-legal/privacy-policy.ko.md, specs/korean-app-legal/privacy-policy.en.md
## 내용
spec.md 2항의 11개 항목을 모두 포함. 분량 각 A4 약 2쪽. 구글 로그인(이메일·이름), 결제는 Polar가 처리하며 카드정보는 운영자가 저장하지 않음, 국외 이전·수탁 표(구글, Polar, 음성인식, 호스팅), GDPR/CCPA 최소 문구(판매하지 않음, 열람·삭제·이동 요청권).
