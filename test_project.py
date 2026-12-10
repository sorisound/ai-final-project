# test_project.py
import pytest

import config
from main import 읽기, 정제

설정 = config.DOMAINS["공부시간"]


def 행(날짜, 과목, 시간):
    """csv.DictReader 가 주는 것과 같은 모양(값은 모두 문자열)의 행 사전"""
    return {설정["날짜열"]: 날짜, 설정["분류열"]: 과목, 설정["수치열"]: 시간}


# 1) 정상
def test_정상_제대로_된_행은_그대로_남는다():
    남김, 버림 = 정제([행("2024-03-01", "수학", "120")], 설정)

    assert 남김 == [("2024-03-01", "수학", 120)]
    assert sum(버림.values()) == 0


# 2) 예외
def test_예외_시간이_비면_버려지고_수치가_비어_있음이_1이다():
    남김, 버림 = 정제([행("2024-03-01", "수학", "")], 설정)

    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


# 3) 경계값 (>= 를 > 로 고친 것)
def test_경계값_600은_남는다():
    남김, 버림 = 정제([행("2024-03-01", "수학", "600")], 설정)

    assert len(남김) == 1
    assert 남김[0][2] == 600
    assert 버림["범위 밖"] == 0


# 4) 고친 것 ① — try/except 가 에러를 삼키지 않는다
def test_없는_파일은_FileNotFoundError로_멈춘다(tmp_path):
    with pytest.raises(FileNotFoundError):
        읽기(tmp_path / "없는파일.csv")


# 5) 고친 것 ② — 공백·영어 표기가 한 과목으로 묶인다
def test_공백과_영어_표기가_수학_하나로_묶인다():
    행들 = [
        행("2024-03-01", "수학", "30"),
        행("2024-03-02", "수 학", "40"),
        행("2024-03-03", "Math", "50"),
    ]
    남김, _ = 정제(행들, 설정)

    assert len(남김) == 3
    assert {분류 for _, 분류, _ in 남김} == {"수학"}
