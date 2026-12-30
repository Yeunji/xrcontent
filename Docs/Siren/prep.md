# AR 캐릭터 프로젝트 준비물

2026년 12월 26일에 쓴 초안입니다. 이후에 정한 내용은 [README](README.md)에 있습니다.

캐릭터 시트, AR 스토리보드, 가벼운 3D 캐릭터, 사운드, 테스트할 폰과 언리얼 환경이 필요합니다. 폰에 캐릭터를 띄우는 모바일 AR을 언리얼로 만드는 것을 기준으로 정리했습니다.

## 먼저 정할 것

- [ ] 테스트할 폰: 아이폰인지 안드로이드인지에 따라 설치할 도구와 비용이 달라집니다.

- [ ] 캐릭터 체형: 두 발로 서는 사람형이면 Mixamo 자동 리깅을 쓸 수 있습니다. [네발 동물, 큰 꼬리나 날개, 큰 머리카락과 옷은 맞지 않습니다](https://helpx.adobe.com/au/creative-cloud/faq/mixamo-faq.html).

- [ ] 놓일 자리와 크기: 책상 위 15cm인지, 바닥에 선 사람 크기인지 정합니다.

## 캐릭터 시트

3D로 옮기려면 앞, 옆, 뒤 그림이 같은 비율이어야 합니다. 필수 여부는 이 프로젝트 기준의 제안이며, 항목은 [3D 모델러용 캐릭터 시트 팁](https://www.creativebloq.com/how-to/character-sheets-15-top-tips-for-3d-modelling)을 참고했습니다.

| 항목        | 그릴 내용                                                     | 필요도      |
|-------------|---------------------------------------------------------------|-------------|
| 턴어라운드  | 앞, 옆, 뒤와 3/4 각도. T포즈로 그리고 관절 높이에 가로 안내선 | 필수        |
| 몸 기본형   | 옷과 장식을 뺀 몸                                             | 필수        |
| 색과 재질   | 색상 코드, 천이나 금속 같은 재질 견본                         | 필수        |
| 크기 기준   | 실제 공간에서의 키(cm)와 손이나 컵 옆 비교 그림               | 필수        |
| 표정        | 기쁨, 슬픔, 화남 등 기본 감정                                 | 필수        |
| 동작 포즈   | 대기, 등장, 반응, 퇴장                                        | 필수        |
| 소품과 세부 | 액세서리 확대 그림, 옆모습에서 가려지는 팔                    | 있으면 좋음 |
| 성격 메모   | 이름, 한 줄 성격, 말투                                        | 있으면 좋음 |

## AR 스토리보드

화면 속 그림만이 아니라 관객이 어디에 서서 폰을 어디로 비추는지도 그립니다. 항목은 [디자이니움의 AR 스토리보드 글](https://note.com/thedesignium/n/ndf1fb104e87f?hl=ko)을 바탕으로 했습니다.

- [ ] 관객의 위치와 폰을 비추는 방향

- [ ] 캐릭터가 나타나는 자리와 크기

- [ ] 움직임과 이펙트가 생기는 위치

- [ ] 관객의 행동과 캐릭터의 반응

- [ ] 효과음이 나는 순간

- [ ] 다음 장면으로 넘어가는 조건

## 3D와 사운드 파일

- [ ] 3D 캐릭터: 리토폴로지를 마친 FBX. [Mixamo는 FBX, OBJ, ZIP을 받습니다](https://helpx.adobe.com/creative-cloud/help/mixamo-rigging-animation.html).

- [ ] 자동 리깅 조건: [중립 포즈, 끊긴 부분 없는 메시, 원점 배치, 캐릭터만 든 파일](https://helpx.adobe.com/au/creative-cloud/faq/mixamo-faq.html)

- [ ] 폴리곤: 약 1만 삼각형에서 시작하기를 제안합니다. 안드로이드 문서의 [단독 캐릭터 예시가 약 11,000개](https://developer.android.com/games/optimize/geometry)이며, 정해진 상한은 아닙니다.

- [ ] 텍스처: 기본색과 노멀맵. 잔주름은 폴리곤 대신 노멀맵으로 표현합니다.

- [ ] 애니메이션: 대기, 등장, 반응, 퇴장

- [ ] 사운드: 등장음, 반응음, 배경음과 각각의 사용 허가 출처

## 언리얼과 폰

시작은 언리얼의 [Handheld AR 템플릿](https://dev.epicgames.com/documentation/en-us/unreal-engine/handheld-ar-template-quickstart-in-unreal-engine)이 가장 쉽습니다. 평면 인식과 물체 놓기, 이동, 회전, 크기 조절이 들어 있습니다.

|               | 아이폰                                                                                                                                   | 안드로이드                                                                                                                                             |
|---------------|------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------|
| 폰            | [iPhone 11 이상, iOS 17 이상](https://dev.epicgames.com/documentation/unreal-engine/ios-ipados-tvos-quick-start-guide-for-unreal-engine) | [ARCore 지원 기기](https://dev.epicgames.com/documentation/en-us/unreal-engine/arcore-prerequisites-in-unreal-engine)                                  |
| 컴퓨터와 도구 | Mac, Xcode 26.1.1 권장                                                                                                                   | [Android Studio와 AndroidSetup 스크립트](https://dev.epicgames.com/documentation/en-us/unreal-engine/handheld-ar-template-quickstart-in-unreal-engine) |
| 계정          | Apple 개발자 계정                                                                                                                        | 내 폰에 직접 설치하는 테스트는 스토어 등록이 필요 없음                                                                                                 |

아이폰 조건은 언리얼 5.8 문서 기준입니다. 에픽 문서는 연회비가 있는 Apple 개발자 계정을 안내합니다. Apple의 [무료 개인 팀](https://developer.apple.com/support/compare-memberships)으로도 자기 기기 테스트는 되지만, 7일마다 다시 설치해야 하고 기기는 3대까지입니다. 전시 때는 만료일을 꼭 확인하세요.

폰 외에 USB 케이블과, 무늬가 있고 밝은 테스트 공간도 준비합니다.

## 만드는 순서

1.  폰, 캐릭터 체형, 놓일 자리를 정합니다.

2.  기본 도형을 넣은 AR 템플릿을 폰에 먼저 설치해 봅니다.

3.  캐릭터 시트와 AR 스토리보드를 그립니다.

4.  3D로 만들고 리토폴로지, 리깅, 애니메이션을 진행합니다.

5.  템플릿의 물체를 내 캐릭터로 바꾸고 사운드를 넣습니다.

6.  실제 공간에서 크기, 조명, 동선을 확인하고 고칩니다.
