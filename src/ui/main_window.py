import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QListWidget, QTextEdit, QLabel, QLineEdit, 
                             QDialog, QFormLayout, QComboBox, QDateTimeEdit, QMessageBox,
                             QGridLayout, QSpinBox, QFrame)
from PySide6.QtCore import Qt, QDateTime, QDate, QTime, QSize
from PySide6.QtGui import QIcon
from src.db.manager import DatabaseManager
from src.engine.saju_engine import SajuEngine
from src.llm.writer import LLMWriter
from src.utils.security import save_api_key, get_api_key
from src.utils.path_utils import get_resource_path

STYLESHEET = """
QMainWindow {
    background-color: #FDFBF7;
}
QWidget {
    background-color: #FDFBF7;
    color: #4A4A4A;
    font-family: 'Gungsuh', '궁서', serif;
    font-size: 16px;
}
QPushButton {
    background-color: #E8E2D9;
    color: #5D5D5D;
    border: 1px solid #D1C7B7;
    border-radius: 6px;
    padding: 8px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #D1C7B7;
}
QPushButton#action_btn {
    background-color: #C2B280;
    color: white;
    font-size: 15px;
    border: none;
}
QListWidget {
    background-color: white;
    border: 1px solid #E0DCD5;
    border-radius: 4px;
    padding: 5px;
}
QListWidget::item:selected {
    background-color: #F2EDE4;
    color: #A67C52;
}
QTextEdit {
    background-color: white;
    border: 1px solid #E0DCD5;
    border-radius: 4px;
    padding: 15px;
    font-size: 18px;
    line-height: 1.6;
}
QLabel#title {
    font-size: 17px;
    font-weight: bold;
    color: #8C7B6C;
    margin-bottom: 5px;
}
QLineEdit, QComboBox, QSpinBox {
    background-color: white;
    border: 1px solid #E0DCD5;
    border-radius: 4px;
    padding: 6px;
    color: #4A4A4A;
    min-height: 25px;
}
QSpinBox::up-arrow, QSpinBox::down-arrow {
    image: none;
    border: none;
    width: 0;
    height: 0;
}
QSpinBox::up-button, QSpinBox::down-button {
    width: 0;
    height: 0;
    border: none;
}
"""

class ProfileDialog(QDialog):
    def __init__(self, parent=None, profile_data=None):
        super().__init__(parent)
        self.setWindowTitle("프로필 " + ("수정" if profile_data else "등록"))
        self.setWindowIcon(QIcon(get_resource_path("icon.png")))
        self.setMinimumWidth(450)
        self.setStyleSheet(STYLESHEET + """
            QSpinBox::up-button, QSpinBox::down-button { width: 0px; }
        """)
        
        layout = QVBoxLayout(self)
        
        title = QLabel("기본 정보 " + ("수정" if profile_data else "등록"))
        title.setObjectName("title")
        layout.addWidget(title)
        
        form = QFormLayout()
        
        self.name_edit = QLineEdit()
        self.gender_combo = QComboBox()
        self.gender_combo.addItems(["남성", "여성", "기타"])
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(["양력", "음력"])
        
        self.birthplace_edit = QLineEdit()
        self.birthplace_edit.setPlaceholderText("예: 서울, 부산 (선택사항)")
        
        # 날짜/시간 선택
        date_widget = QWidget()
        date_grid = QGridLayout(date_widget)
        date_grid.setContentsMargins(0,0,0,0)
        
        # 기본값 또는 기존 데이터 설정
        if profile_data:
            y, m, d = map(int, profile_data['birth_date'].split('-'))
            h_str, mm_str = profile_data['birth_time'].split(':')
            h, mm = int(h_str), int(mm_str)
            
            self.name_edit.setText(profile_data['name'])
            self.gender_combo.setCurrentText(profile_data['gender'])
            self.type_combo.setCurrentText("양력" if profile_data['is_solar'] == 1 else "음력")
            self.birthplace_edit.setText(profile_data.get('birthplace', ''))
        else:
            now = QDateTime.currentDateTime()
            y, m, d = now.date().year(), now.date().month(), now.date().day()
            h, mm = now.time().hour(), now.time().minute()
            
        self.year_spin = QSpinBox(); self.year_spin.setRange(1900, 2100); self.year_spin.setValue(y)
        self.month_spin = QSpinBox(); self.month_spin.setRange(1, 12); self.month_spin.setValue(m)
        self.day_spin = QSpinBox(); self.day_spin.setRange(1, 31); self.day_spin.setValue(d)
        
        date_grid.addWidget(self.year_spin, 0, 0); date_grid.addWidget(QLabel("년"), 0, 1)
        date_grid.addWidget(self.month_spin, 0, 2); date_grid.addWidget(QLabel("월"), 0, 3)
        date_grid.addWidget(self.day_spin, 0, 4); date_grid.addWidget(QLabel("일"), 0, 5)
        
        time_widget = QWidget()
        time_grid = QHBoxLayout(time_widget)
        time_grid.setContentsMargins(0,0,0,0)
        
        self.unknown_time_check = QComboBox()
        self.unknown_time_check.addItems(["시간 입력", "시간 모름"])
        
        self.am_pm_combo = QComboBox()
        self.am_pm_combo.addItems(["오전", "오후"])
        
        self.hour_edit = QLineEdit()
        self.hour_edit.setFixedWidth(40)
        self.hour_edit.setPlaceholderText("시")
        
        self.min_edit = QLineEdit()
        self.min_edit.setFixedWidth(40)
        self.min_edit.setPlaceholderText("분")
        
        if h >= 12:
            self.am_pm_combo.setCurrentText("오후")
            self.hour_edit.setText(str(h - 12 if h > 12 else 12))
        else:
            self.am_pm_combo.setCurrentText("오전")
            self.hour_edit.setText(str(h if h > 0 else 12))
            
        self.min_edit.setText(f"{mm:02d}")
        
        time_grid.addWidget(self.unknown_time_check)
        time_grid.addWidget(self.am_pm_combo)
        time_grid.addWidget(self.hour_edit); time_grid.addWidget(QLabel("시"))
        time_grid.addWidget(self.min_edit); time_grid.addWidget(QLabel("분"))
        
        # 시간 모름 상태에 따른 활성화 제어
        self.unknown_time_check.currentIndexChanged.connect(
            lambda idx: [c.setEnabled(idx == 0) for c in [self.am_pm_combo, self.hour_edit, self.min_edit]]
        )

        form.addRow("성함:", self.name_edit)
        form.addRow("성별:", self.gender_combo)
        form.addRow("구분:", self.type_combo)
        form.addRow("출생지:", self.birthplace_edit)
        form.addRow("생년월일:", date_widget)
        form.addRow("태어난 시:", time_widget)
        
        layout.addLayout(form)
        
        self.save_btn = QPushButton("저장하기" if profile_data else "등록하기")
        self.save_btn.setObjectName("action_btn")
        self.save_btn.clicked.connect(self.accept)
        layout.addWidget(self.save_btn)

    def get_data(self):
        if self.unknown_time_check.currentText() == "시간 모름":
            h, mm = 12, 0 # 시간이 모르는 경우 정오(12:00)로 기본값 처리 (sajupy/명리 관습)
        else:
            try:
                h = int(self.hour_edit.text())
                mm = int(self.min_edit.text() if self.min_edit.text() else 0)
            except ValueError:
                h, mm = 12, 0
                
            if self.am_pm_combo.currentText() == "오후":
                if h < 12: h += 12
            else:
                if h == 12: h = 0
            
        return {
            "name": self.name_edit.text(),
            "gender": self.gender_combo.currentText(),
            "birthplace": self.birthplace_edit.text(),
            "birth_date": f"{self.year_spin.value():04d}-{self.month_spin.value():02d}-{self.day_spin.value():02d}",
            "birth_time": f"{h:02d}:{mm:02d}",
            "is_solar": 1 if self.type_combo.currentText() == "양력" else 0
        }

class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("비밀 키 설정")
        self.setWindowIcon(QIcon(get_resource_path("icon.png")))
        self.setMinimumWidth(350)
        self.setStyleSheet(STYLESHEET)
        
        layout = QVBoxLayout(self)
        title = QLabel("AI 연결 설정")
        title.setObjectName("title")
        layout.addWidget(title)
        
        form = QFormLayout()
        self.key_edit = QLineEdit()
        self.key_edit.setEchoMode(QLineEdit.Password)
        self.key_edit.setPlaceholderText("sk-...")
        current_key = get_api_key()
        if current_key:
            self.key_edit.setText(current_key)
            
        form.addRow("OpenAI API Key:", self.key_edit)
        layout.addLayout(form)
        
        save_btn = QPushButton("키 저장")
        save_btn.setObjectName("action_btn")
        save_btn.clicked.connect(self.save)
        layout.addWidget(save_btn)

    def save(self):
        save_api_key(self.key_edit.text())
        QMessageBox.information(self, "성공", "API 키가 안전하게 보관되었습니다.")
        self.accept()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Fortune Cookie - 천명(天命)")
        self.setWindowIcon(QIcon(get_resource_path("icon.png")))
        self.resize(1100, 800)
        self.setStyleSheet(STYLESHEET)
        
        self.db = DatabaseManager()
        self.engine = SajuEngine()
        self.writer = LLMWriter()
        self.profiles = []
        self.secret_click_count = 0
        
        self.setup_ui()
        self.refresh_profiles()

    def setup_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QHBoxLayout(main_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 왼쪽: 프로필 목록 사이드바
        left_panel = QFrame()
        left_panel.setFrameShape(QFrame.StyledPanel)
        left_layout = QVBoxLayout(left_panel)
        
        title_layout = QHBoxLayout()
        side_title = QLabel("프로필 목록")
        side_title.setObjectName("title")
        title_layout.addWidget(side_title)
        
        self.secret_btn = QPushButton()
        self.secret_btn.setIcon(QIcon(get_resource_path("icon.png")))
        self.secret_btn.setIconSize(QSize(16, 16))
        self.secret_btn.setFixedSize(24, 24)
        self.secret_btn.setFlat(True)
        self.secret_btn.setCheckable(True)
        self.secret_btn.setStyleSheet("border: none;") 
        self.secret_btn.clicked.connect(self.on_secret_click)
        title_layout.addWidget(self.secret_btn)
        title_layout.addStretch()
        
        left_layout.addLayout(title_layout)
        
        self.profile_list = QListWidget()
        self.profile_list.setSelectionMode(QListWidget.ExtendedSelection)
        left_layout.addWidget(self.profile_list)
        
        btn_layout = QGridLayout()
        add_btn = QPushButton("새 프로필")
        add_btn.clicked.connect(self.add_profile)
        
        edit_btn = QPushButton("수정")
        edit_btn.clicked.connect(self.edit_profile)
        
        del_btn = QPushButton("삭제")
        del_btn.setStyleSheet("background-color: #f38ba8; color: white;")
        del_btn.clicked.connect(self.delete_profile)
        
        btn_layout.addWidget(add_btn, 0, 0)
        btn_layout.addWidget(edit_btn, 0, 1)
        btn_layout.addWidget(del_btn, 1, 0, 1, 2)
        left_layout.addLayout(btn_layout)
        
        settings_btn = QPushButton("환경 설정")
        settings_btn.clicked.connect(self.open_settings)
        left_layout.addWidget(settings_btn)
        
        layout.addWidget(left_panel, 1)
        
        # 오른쪽: 결과 메인 화면
        right_panel = QVBoxLayout()
        
        action_layout = QHBoxLayout()
        self.full_btn = QPushButton("전체 분석")
        self.full_btn.setObjectName("action_btn")
        self.full_btn.clicked.connect(self.generate_full_report)
        
        self.year_btn = QPushButton("올해 운세")
        self.year_btn.setObjectName("action_btn")
        self.year_btn.clicked.connect(self.generate_yearly_report)

        self.month_btn = QPushButton("이번달 운세")
        self.month_btn.setObjectName("action_btn")
        self.month_btn.clicked.connect(self.generate_monthly_report)

        self.daily_btn = QPushButton("오늘의 운세")
        self.daily_btn.setObjectName("action_btn")
        self.daily_btn.clicked.connect(self.generate_daily_report)
        
        self.comp_btn = QPushButton("프로필 궁합")
        self.comp_btn.setObjectName("action_btn")
        self.comp_btn.clicked.connect(self.generate_compatibility_report)
        
        action_layout.addWidget(self.full_btn)
        action_layout.addWidget(self.year_btn)
        action_layout.addWidget(self.month_btn)
        action_layout.addWidget(self.daily_btn)
        action_layout.addWidget(self.comp_btn)
        
        right_panel.addLayout(action_layout)
        
        self.result_area = QTextEdit()
        self.result_area.setReadOnly(True)
        self.result_area.setPlaceholderText("좌측 목록에서 프로필을 선택하고 위의 분석 버튼을 눌러 운명(天命)을 확인하십시오.")
        right_panel.addWidget(self.result_area)
        
        layout.addLayout(right_panel, 3)

    def refresh_profiles(self):
        self.profile_list.clear()
        self.profiles = self.db.get_all_profiles()
        for p in self.profiles:
            self.profile_list.addItem(f"{p['name']} ({p['birth_date']} {p['birth_time']})")

    def on_secret_click(self):
        self.secret_click_count += 1
        
        # 체크 상태에 따른 아이콘 크기 변경
        if self.secret_btn.isChecked():
            self.secret_btn.setIconSize(QSize(30, 30))
            self.secret_btn.setFixedSize(36, 36)
        else:
            self.secret_btn.setIconSize(QSize(16, 16))
            self.secret_btn.setFixedSize(24, 24)

        if self.secret_click_count >= 5:
            QMessageBox.information(self, "❤️", "가영아 사랑해~❤️")
            self.secret_click_count = 0 # 리셋

    def add_profile(self):
        dlg = ProfileDialog(self)
        if dlg.exec():
            data = dlg.get_data()
            if data['name']:
                self.db.add_profile(**data)
                self.refresh_profiles()

    def edit_profile(self):
        profile = self.get_selected_profile()
        if not profile: return
        
        dlg = ProfileDialog(self, profile_data=profile)
        if dlg.exec():
            data = dlg.get_data()
            if data['name']:
                self.db.update_profile(profile['id'], **data)
                self.refresh_profiles()

    def delete_profile(self):
        idx = self.profile_list.currentRow()
        if idx >= 0:
            p_id = self.profiles[idx]['id']
            self.db.delete_profile(p_id)
            self.refresh_profiles()

    def open_settings(self):
        dlg = SettingsDialog(self)
        dlg.exec()

    def get_selected_profile(self):
        selected_indices = self.profile_list.selectedIndexes()
        if not selected_indices:
            QMessageBox.warning(self, "경고", "프로필을 선택해주세요.")
            return None
        return self.profiles[selected_indices[0].row()]

    def generate_full_report(self):
        profile = self.get_selected_profile()
        if not profile: return
        
        self.result_area.setText("사주 원국을 분석 중입니다...")
        QApplication.processEvents()
        
        try:
            y, m, d = map(int, profile['birth_date'].split('-'))
            h, mm = map(int, profile['birth_time'].split(':'))
            analysis = self.engine.analyze_full_saju(
                y, m, d, h, mm, 
                is_solar=(profile['is_solar'] == 1),
                birthplace=profile.get('birthplace')
            )
            report = self.writer.generate_report("full", analysis)
            self.result_area.setMarkdown(f"# {profile['name']}님의 사주(원국) 리포트\n\n{report}")
        except Exception as e:
            self.result_area.setText(f"오류: {str(e)}")

    def generate_yearly_report(self):
        profile = self.get_selected_profile()
        if not profile: return
        
        self.result_area.setText("올해의 운세(세운)를 분석 중입니다...")
        QApplication.processEvents()
        
        try:
            from datetime import datetime
            now = datetime.now()
            y, m, d = map(int, profile['birth_date'].split('-'))
            h, mm = map(int, profile['birth_time'].split(':'))
            analysis = self.engine.analyze_full_saju(y, m, d, h, mm, is_solar=(profile['is_solar'] == 1))
            yearly_data = self.engine.get_yearly_fortune(analysis, now.year)
            
            report = self.writer.generate_report("yearly", {"profile": analysis, "yearly": yearly_data})
            self.result_area.setMarkdown(f"# {profile['name']}님의 {now.year}년 신년운세\n\n{report}")
        except Exception as e:
            self.result_area.setText(f"오류: {str(e)}")

    def generate_monthly_report(self):
        profile = self.get_selected_profile()
        if not profile: return
        
        self.result_area.setText("이달의 운세(월운)를 분석 중입니다...")
        QApplication.processEvents()
        
        try:
            from datetime import datetime
            now = datetime.now()
            y, m, d = map(int, profile['birth_date'].split('-'))
            h, mm = map(int, profile['birth_time'].split(':'))
            analysis = self.engine.analyze_full_saju(y, m, d, h, mm, is_solar=(profile['is_solar'] == 1))
            monthly_data = self.engine.get_monthly_fortune(analysis, now.year, now.month)
            
            report = self.writer.generate_report("monthly", {"profile": analysis, "monthly": monthly_data})
            self.result_area.setMarkdown(f"# {profile['name']}님의 {now.month}월 월간운세\n\n{report}")
        except Exception as e:
            self.result_area.setText(f"오류: {str(e)}")

    def generate_daily_report(self):
        profile = self.get_selected_profile()
        if not profile: return
        
        self.result_area.setText("오늘의 운세를 확인 중입니다...")
        QApplication.processEvents()
        
        try:
            y, m, d = map(int, profile['birth_date'].split('-'))
            h, mm = map(int, profile['birth_time'].split(':'))
            analysis = self.engine.analyze_full_saju(y, m, d, h, mm, is_solar=(profile['is_solar'] == 1))
            
            from datetime import datetime
            today = datetime.now().strftime("%Y-%m-%d")
            daily_analysis = self.engine.get_daily_fortune(analysis, today)
            
            report = self.writer.generate_report("daily", {"profile": analysis, "daily": daily_analysis})
            self.result_area.setMarkdown(f"# {profile['name']}님의 오늘의 운세 ({today})\n\n{report}")
        except Exception as e:
            self.result_area.setText(f"오류: {str(e)}")

    def generate_compatibility_report(self):
        # 2명을 선택해야 하므로 간단히 체크
        selected_indices = self.profile_list.selectedIndexes()
        if len(selected_indices) != 2:
            QMessageBox.warning(self, "경고", "궁합을 보려면 프로필 목록에서 Ctrl 또는 Shift를 누른 채 2명을 선택해주세요.")
            return

        p1 = self.profiles[selected_indices[0].row()]
        p2 = self.profiles[selected_indices[1].row()]

        self.result_area.setText("궁합을 분석 중입니다...")
        QApplication.processEvents()

        try:
            # P1 분석
            y1, m1, d1 = map(int, p1['birth_date'].split('-'))
            h1, mm1 = map(int, p1['birth_time'].split(':'))
            analysis1 = self.engine.analyze_full_saju(
                y1, m1, d1, h1, mm1, 
                is_solar=(p1['is_solar'] == 1),
                birthplace=p1.get('birthplace')
            )

            # P2 분석
            y2, m2, d2 = map(int, p2['birth_date'].split('-'))
            h2, mm2 = map(int, p2['birth_time'].split(':'))
            analysis2 = self.engine.analyze_full_saju(
                y2, m2, d2, h2, mm2, 
                is_solar=(p2['is_solar'] == 1),
                birthplace=p2.get('birthplace')
            )

            # 궁합 분석
            comp_analysis = self.engine.analyze_compatibility(analysis1, analysis2)

            # 이스터에그: 이세준 & 한가영 궁합 9999점
            is_destiny = self.secret_btn.isChecked() and (
                (p1['name'] == "이세준" and p2['name'] == "한가영") or
                (p1['name'] == "한가영" and p2['name'] == "이세준")
            )
            
            if is_destiny:
                comp_analysis['score'] = 9999
                comp_analysis['is_destiny_mode'] = True

            report = self.writer.generate_report("compatibility", {
                "person1": analysis1,
                "person2": analysis2,
                "compatibility": comp_analysis
            })
            self.result_area.setMarkdown(f"# {p1['name']} & {p2['name']} 궁합 리포트\n\n{report}")
        except Exception as e:
            self.result_area.setText(f"오류: {str(e)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
