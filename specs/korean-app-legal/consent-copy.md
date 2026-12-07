# [SERVICE_NAME] 동의 문구 / Consent Copy (ko/en)

> 근거: spec.md 4항, 이용약관 제3·5·6·7조, 개인정보처리방침 1·6·10항. 광고·마케팅 수신 동의 체크박스는 없음.

## 1. 가입 화면 필수 체크박스 (이메일 가입 · 구글 최초 가입 공통)

| 키 | 한국어 | English | 링크 텍스트 (ko / en) | 링크 대상 |
|---|---|---|---|---|
| consent.terms | [필수] [SERVICE_NAME] 이용약관에 동의합니다. | [Required] I agree to the [SERVICE_NAME] Terms of Service. | 이용약관 보기 / View Terms of Service | 이용약관 전문 |
| consent.privacy | [필수] 개인정보 수집·이용에 동의합니다. | [Required] I agree to the collection and use of my personal information. | 개인정보처리방침 보기 / View Privacy Policy | 개인정보처리방침 전문 |
| consent.age | [필수] 만 14세 이상입니다. | [Required] I am at least 14 years old. | 없음 / none | - |

- 세 항목을 모두 체크해야 가입 버튼 활성화. 선택 동의 항목 없음.
- 개인정보 동의 아래 보조 문구 (consent.privacy.detail)
  - ko: 수집 항목: 이메일, 비밀번호(암호화 저장), 구독·결제 상태. 구글 로그인 시 이름 추가. 탈퇴 시 파기합니다.
  - en: We collect your email, password (stored encrypted), and subscription/payment status, plus your name if you sign in with Google. We delete them when you leave.

### 구글 로그인 최초 가입 / First sign-up with Google
- 구글 인증 직후, 위 3개 체크박스와 동일한 화면을 표시한다 (동의 전에는 계정 생성 안 함).
- consent.google.intro
  - ko: 구글 계정(이메일, 이름)으로 처음 가입합니다. 아래 내용에 동의하면 가입이 완료됩니다.
  - en: You are signing up for the first time with your Google account (email and name). Agree below to finish signing up.

## 2. 마이크 권한 사전 안내 (기능 최초 사용 시, OS 권한 요청 직전)

| 키 | 한국어 | English |
|---|---|---|
| consent.mic.title | 마이크 사용 안내 | About microphone use |
| consent.mic.body | 발음 평가와 음성 인식을 위해서만 마이크를 사용합니다. 음성은 녹음해 저장하지 않으며, 인식 결과를 받는 동안에만 처리됩니다. 허용하지 않으면 발음 평가와 음성 인식 기능만 제한되고, 다른 기능은 계속 쓸 수 있습니다. | We use the microphone only for pronunciation scoring and speech recognition. Your voice is not recorded or stored; it is processed only while we get the recognition result. If you do not allow it, only those two features are limited, and everything else still works. |
| consent.mic.continue | 계속 | Continue |
| consent.mic.later | 나중에 | Not now |

## 3. 구독 결제 전 고지 (약관 제6·7조와 일치)

| 키 | 한국어 | English |
|---|---|---|
| consent.sub.title | 구독 결제 안내 | Before you subscribe |
| consent.sub.price | 가격과 결제 주기: {price} / {period} | Price and billing period: {price} / {period} |
| consent.sub.renew | 해지하기 전까지 {period}마다 같은 금액으로 자동 갱신됩니다. 다음 결제일: {nextDate} | Renews automatically at the same price every {period} until you cancel. Next billing date: {nextDate} |
| consent.sub.cancel | 다음 결제일 전까지 서비스의 구독 관리 화면 또는 Polar 구독 관리 페이지에서 해지할 수 있습니다. 해지해도 결제한 기간이 끝날 때까지 이용할 수 있습니다. | You can cancel before the next billing date from the subscription settings in the app or on Polar's subscription page. You keep access until the end of the period you paid for. |
| consent.sub.polar | 결제는 웹사이트에서 Merchant of Record인 Polar가 처리하며, 운영자는 카드 정보를 저장하지 않습니다. | Payment is handled on the website by Polar, the Merchant of Record. We do not store your card details. |
| consent.sub.refund | 환불은 Polar 환불 정책과 관련 법령에 따릅니다. (이용약관 제7조) | Refunds follow Polar's refund policy and applicable law. (Terms, Article 7) |
| consent.sub.link | 이용약관 제6·7조 보기 | View Terms, Articles 6 and 7 |
| consent.sub.confirm | 위 내용을 확인했으며 구독합니다 | I have read the above and want to subscribe |

## 4. 리소스 키 요약

`consent.terms` · `consent.privacy` · `consent.privacy.detail` · `consent.age` · `consent.link.terms` · `consent.link.privacy` · `consent.google.intro` · `consent.mic.{title,body,continue,later}` · `consent.sub.{title,price,renew,cancel,polar,refund,link,confirm}`

- 링크 텍스트 키: consent.link.terms = 이용약관 보기 / View Terms of Service, consent.link.privacy = 개인정보처리방침 보기 / View Privacy Policy
- `{price}`, `{period}`, `{nextDate}`는 런타임 치환 값. `[SERVICE_NAME]`은 플레이스홀더로 유지.
