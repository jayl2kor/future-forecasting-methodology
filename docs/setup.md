# 환경 설정 가이드

## 1. Python 환경

### 가상환경 생성

```bash
cd kaist
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Java (KoNLPy 의존성)

KoNLPy는 Java를 필요로 합니다.

```bash
# macOS
brew install openjdk
sudo ln -sfn $(brew --prefix openjdk)/libexec/openjdk.jdk /Library/Java/JavaVirtualMachines/openjdk.jdk

# Ubuntu
sudo apt install default-jdk
```

### Mecab (선택 — 성능 향상)

Mecab은 선택사항입니다. 설치하지 않으면 Okt가 자동으로 사용됩니다.

```bash
# macOS
brew install mecab mecab-ko mecab-ko-dic
pip install mecab-python3

# Linux
bash <(curl -s https://raw.githubusercontent.com/konlpy/konlpy/master/scripts/mecab.sh)
```

### 한글 폰트 (Word Cloud용)

```bash
# macOS
brew install font-nanum-gothic

# Ubuntu
sudo apt install fonts-nanum
```

## 2. API 키 설정

`.env.example`을 복사하여 `.env` 파일을 생성하고 API 키를 입력합니다.

```bash
cp .env.example .env
```

### 각 서비스 API 키 발급

| 서비스 | 가입 URL | 비용 |
|--------|----------|------|
| KOSIS | https://kosis.kr/openapi/ → 오픈API 신청 | 무료 |
| ECOS | https://ecos.bok.or.kr/api/#/ → 인증키 신청 | 무료 |
| OpenDART | https://opendart.fss.or.kr/ → API키 신청 | 무료 |
| Naver Developers | https://developers.naver.com/ → 애플리케이션 등록 → 검색 API | 무료 |

## 3. 빅카인즈 데이터 다운로드

빅카인즈는 API가 없으므로 웹에서 직접 다운로드합니다.

1. https://bigkinds.or.kr 접속 → 회원가입/로그인
2. **뉴스검색·분석** 메뉴
3. 부문별 검색 후 **엑셀 다운로드**
4. 다운로드한 파일을 아래 경로에 저장:

```
data/raw/bigkinds/
├── public/          # 공공 부문 검색 결과
├── manufacturing/   # 제조업 검색 결과
└── it/              # IT 부문 검색 결과
```

검색 쿼리는 `notebooks/01_data_collection.ipynb`에서 확인할 수 있습니다.

## 4. Jupyter 노트북 실행

```bash
source .venv/bin/activate
jupyter notebook notebooks/
```

순서대로 실행:
1. `01_data_collection.ipynb` — 데이터 수집
2. `02_text_preprocessing.ipynb` — 텍스트 전처리
3. `03_tfidf_analysis.ipynb` — TF-IDF 분석
4. `04_wordcloud.ipynb` — Word Cloud 시각화

## 5. 트러블슈팅

### KoNLPy 설치 실패
```
java.lang.UnsatisfiedLinkError
```
→ Java가 설치되어 있는지 확인: `java -version`

### Mecab 실패
```
MeCab is not installed
```
→ 무시해도 됩니다. Okt가 자동으로 사용됩니다.

### Word Cloud 한글 깨짐
→ NanumGothic 폰트 설치 확인 후 `WordCloudGenerator(font_path="/path/to/font.ttf")` 직접 지정
