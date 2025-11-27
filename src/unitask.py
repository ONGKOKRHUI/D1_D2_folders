"""
Author: Ong Kok Rhui
Description: Main execution file for the UniTask Manager application.
"""

from src.console_view import ConsoleUI
from src.data_handler import DataHandler
from src.academic_manager import AcademicManager
import src.application_settings as settings

class UniTask():
    '''
    This class is responsible for initialising UniTask Manager data and executing
    the UniTask Manager software.
    '''
    def run(self):
        """
        Initializes and runs the UniTask Manager application.
        """
        data_handler = DataHandler(settings.DATA_FILE)
        academic_manager = AcademicManager(data_handler)
        academic_manager.load_all_data()
        ui = ConsoleUI(academic_manager)
        ui.run()