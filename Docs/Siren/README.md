# 세이렌의 커피 한 잔

고친 날: 2026-12-30

## 보는 순서

1. [스토리보드](storyboard/siren_storyboard_v6.png): 이야기 아홉 컷과 관객이 서는 자리
2. [캐릭터 시트](character-sheet/siren_character_sheet_v5.png): 세이렌의 앞, 옆, 뒤, 표정, 동작, 색
3. [네 방향에서 본 무대](stage/siren_stage_angles_v3.png): 폰을 어느 쪽에서 비추든 세이렌이 보이는지
4. [3D 모델 미리보기](3d-model/siren_stage_light_preview.png)

## 3D 모델

| 파일 | 내용 |
|---|---|
| [siren_stage_light.blend](3d-model/siren_stage_light.blend) | 최신 Blender 파일(5.3.1로 저장). `Stage`는 전체 무대, `Siren_BasePose`는 팔을 벌린 세이렌 |
| [siren_stage_light.glb](3d-model/siren_stage_light.glb) | 다른 프로그램으로 가져갈 때 쓰는 파일. 전체 무대만 들어 있다 |
| [siren_retopo_compare.png](3d-model/siren_retopo_compare.png) | 면을 줄이기 전과 후 비교. 삼각형 약 37만 7천 개에서 약 5만 2천 개로 줄였다. 비교 그림에는 나중에 뺀 컵과 탁자가 아직 보인다 |
| [original/](3d-model/original) | 면을 줄이기 전의 무거운 파일. 컵과 탁자 모델이 남아 있다 |

뼈대와 애니메이션은 넣지 않았다. 폰에서 돌려 본 파일은 아니다.

## 컵은 실물

- 큰 컵과 탁자는 실제 물건이라 최신 3D 모델에서 뺐다. 그림 속의 큰 컵은 실물 컵의 자리를 보여 준다.
- 바위 위의 작은 커피 세 잔은 AR로 나오는 것이라 모델에 들어 있다.
- 무대 정중앙(0, 0, 0)이 실물 컵 자리다.

## 이야기

1. 컵의 세이렌 그림을 폰으로 비추면 컵 둘레에 바다가 펼쳐진다.
2. 세이렌이 배 밑을 지나다가 사람들이 온 것을 보고 신이 난다.
3. 바위에 자리를 잡고 크흠, 목을 가다듬은 뒤 커피를 같이 마시자고 노래한다.
4. 선원들은 밀랍으로 귀를 막아 노래를 듣지 못하고 지나간다. 세이렌은 아쉬워한다.
5. 결말 제안: 세이렌이 관객 쪽으로 돌아앉아 컵을 내민다. (9번 컷, 아직 정하지 않음)

## 정한 것

- 꼬리는 양갈래, 가슴은 보이지 않게 한다.
- 캐릭터 시트에는 컵을 넣지 않는다.
- 바다는 맑은 물에 매끈한 파도 몇 개. 종이 가닥 파도와 접시처럼 둥근 물판은 쓰지 않는다.
- 관객이 어느 각도에서 봐도 세이렌이 보여야 한다.

## 크기

- 세이렌 약 4cm, 선원 약 3cm
- 배 길이 26cm
- 바위 높이 약 17cm
- 바다 폭 60cm 안팎

## 그 밖의 자료

- [준비물 체크리스트](prep.md)
- [제작 코드](source): 그림과 모델을 만든 Blender Python 코드. `low/`가 가벼운 버전이다. 코드 안의 `/home/user/siren2` 경로는 만들 때 쓴 작업 폴더라서, 다시 돌리려면 자기 폴더로 바꿔야 한다.

## 참고 링크

- [언리얼 AR 프로젝트 설정](https://dev.epicgames.com/documentation/unreal-engine/setting-up-a-new-ar-project-in-unreal-engine?lang=ko)
- [디자이니움 AR 스토리보드 글](https://note.com/thedesignium/n/ndf1fb104e87f?hl=ko)
- [ARCore 이미지 인식 안내](https://developers.google.com/ar/develop/unreal/augmented-images/index)
