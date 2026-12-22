# First, think about the responsibilities.
# Here we have  : check whether the main folder is there, if not, create it.
#                 determine today's date
#                 check whether the subfolder for today's date exists, if not, create it
#                 create new file with today's date and time inside the subfolder
#                 write opening root element <automationErrorLog>
#                 generate 4 error entries with a certain schema, wait 1 minute, insert entries into XML
#                 repeat 9 times (36 errors in total per file in best case)
#                 write closing root element </..>, close file
#                 create new XML file.

from datetime import datetime, timedelta
from tkinter import ttk
import tkinter as tk
from collections.abc import Callable
import threading
import random
import time
import os

class ErrorMaker:
    def __init__(self, c_date, c_time):
        self.date = c_date
        self.time = c_time
        self.timestamp = self.gen_timestamp()
        self.nodeID = self.gen_nodeid()
        self.nodetype = self.gen_nodetype()
        self.errorcode, self.moreinfo = self.gen_errorcode_and_info()
        self.sampleID = self.gen_sampleid()
        self.carrierID = self.gen_carrierid()
        self.offline = self.gen_offline()

    def gen_timestamp(self) -> str:
        return self.date + "T" + self.time

    @staticmethod
    def gen_nodeid() -> str:
        return str(random.randint(1,25))

    def gen_nodetype(self) -> str:
        groups = {("1", "2", "3", "4", "5"): "AAX",
                  ("6", "7", "8", "9", "10"): "BYR",
                  ("11", "12", "13", "14", "15"): "CLA",
                  ("16", "17", "18", "19", "20"): "DAI",
                  ("21", "22", "23", "24", "25"): "EEE" }

        #dictionary comprehension
        nodes = {node_id: node_type for ids, node_type in groups.items() for node_id in ids}
        return nodes[self.nodeID]

    @staticmethod
    def gen_errorcode_and_info() -> tuple[str, str]:
        e_codes = { "E001": "Machine overheated",
                    "E002": "Sensor malfunction detected",
                    "E003": "Carrier failed to reach transfer position",
                    "E004": "Motor overload detected",
                    "E005": "Communication timeout",
                    "E006": "Insufficient pneumatic pressure",
                    "E007": "Barcode could not be read",
                    "E008": "Conveyor belt obstruction detected",
                    "E009": "Gripper failed to release sample"       }

        return random.choice(list(e_codes.items()))

    @staticmethod
    def gen_sampleid() -> str:
        return f"L26{random.randint(0, 99999):05d}DOC{random.randint(0,9)}"

    @staticmethod
    def gen_carrierid() -> str:
        carrier_ids = ["", *range(7)]
        return str(random.choice(carrier_ids))

    @staticmethod
    def gen_offline():
        states = "Yes", "No"
        return states[random.randint(0,1)]
        #or return random.choice(("Yes", "No"))

def get_current_date() -> tuple[str, str]:
    current_dt = datetime.now()
    print (current_dt)
    return ( current_dt.strftime("%Y-%m-%d"),
             current_dt.strftime("%H:%M:%S") )

def create_folders(folder_path: str, c_dt: str) -> str:
    os.makedirs(folder_path, exist_ok=True) #demo_xml_files exist_ok=True says "dont throw exception if folder exists"

    sub_folder = os.path.join(folder_path, c_dt) #demo_xml_files/2026-12-02
    os.makedirs(sub_folder, exist_ok=True)

    #ToDO One folder containing all the files is enough
    return sub_folder

def create_file(sub_folder: str, c_date: str, c_time: str) -> str:
    base_name = "XML_created_at_" + c_time.replace(":", "-")
    counter = 0

    while True:
        suffix = f"_{counter}" if counter > 0 else ""
        file_name = os.path.join(sub_folder, base_name + suffix + ".xml")

        root_tag = "<automationErrorLog>\n"
        try:
            with open(file_name, "x") as file: #x mode raises FileExistsError if the file already exists
                file.write(root_tag)
            return file_name
        except FileExistsError:
            counter += 1


#for 18.12, task: how to assign our class values correctly?
def generate_single_error(c_date, c_time) -> str:
    """<Error timestamp="2025-09-03T10:09:28.357+02:00" nodeID="9" nodetype="CO8"
    errorcode="3AB9" sampleID="" carrierID="" moreinfo="Rack Not Arrived To Transfer Position " Off-line="No"/>"""
    n_e = ErrorMaker(c_date, c_time)

    text =(f"""<Error timestamp="{n_e.timestamp}" nodeID="{n_e.nodeID}" """
           f"""nodetype="{n_e.nodetype}" errorcode="{n_e.errorcode}" sampleID="{n_e.sampleID}" """
           f"""carrierID="{n_e.carrierID}" moreinfo="{n_e.moreinfo}" Off-line="{n_e.offline}"/>""" )

    return text

    # this tomorrow 3.12

def generate_full_xml_file() -> None:
    a_date, a_time = get_current_date()
    folder_path = "demo_xml_files"
    sub_folder = create_folders(folder_path, a_date)
    file_name = create_file(sub_folder, a_date, a_time)

    start = datetime.now()
    try:
        print("Generating dummy file with 100 errors")
        hundred_errors = []
        for i in range(100):
            new_dt = start + timedelta(seconds=(i*30))
            new_date = new_dt.strftime("%Y-%m-%d")
            new_time = new_dt.strftime("%H:%M:%S")
            one_error = generate_single_error(new_date, new_time) + "\n"
            hundred_errors.append(one_error)
        with open(file_name, "a") as file:
            file.write("".join(hundred_errors))

    finally:
        with open(file_name, "a") as f:
            f.write("</automationErrorLog>")

def generate_live_xml_file() -> None:
    while not stop_event.is_set(): #as long as stop_event == False generate errors
        a_date, a_time = get_current_date()
        folder_path = "demo_xml_files"
        sub_folder = create_folders(folder_path, a_date)
        file_name = create_file(sub_folder, a_date, a_time)

        try:
            for _ in range(50):
                c_date, c_time = get_current_date()
                if c_date != a_date:
                    break
                print("Generating new error ..")
                one_error = generate_single_error(c_date, c_time)
                with open(file_name, "a") as file:
                    file.write(one_error + "\n")
                print("Initialize error generation ...")

                should_stop = stop_event.wait(2.5)
                if should_stop: #wait for 20 seconds, if a stop was requested, leave the loop
                    break

        except KeyboardInterrupt: # manually closed
            print("Program abruptly stopped.")
            break

        finally:
            with open(file_name, "a") as file:
                file.write("</automationErrorLog>")

stop_event: threading.Event = threading.Event() #starts as False
worker: threading.Thread | None = None

def _run_background_generator(task: Callable[[], None]) -> None:
    global stop_event
    global worker

    if worker is not None and worker.is_alive():
        stop_event.set() #sets it to True
        return

    stop_event.clear() #sets it False just to be on the safe side!
    worker = threading.Thread(target=task, daemon=True)
    worker.start()

    print(worker.is_alive()) # true if still running




def add_demo(parent) -> None:
    def update_live_button(current_worker: threading.Thread) -> None:
        if worker is not current_worker: #if global worker is None
            return

        if current_worker.is_alive():
            if stop_event.is_set():
                button2.config(text="Stopping...", bg="orange")
            else:
                button2.config(text="● LIVE", bg="lightgreen")

            parent.after(200, lambda: update_live_button(current_worker))
        else:
            button2.config(text="Live XML-generator", bg="lightgray")

    def toggle_live_generator() -> None:
        if worker is not None and worker.is_alive():
            stop_event.set()
            button2.config(text="Stopping...", bg="orange")
            return

        _run_background_generator(generate_live_xml_file)
        if worker is not None:
            update_live_button(worker)

    demo_frame = ttk.Frame(parent)
    demo_frame.grid(row=2, column=1, columnspan=3, sticky="w")

    button = ttk.Button(demo_frame, text="Demo")
    button.grid(row=2, column=1, padx=2)

    button2 = tk.Button(demo_frame, text="Live XML-generator", command=toggle_live_generator)
    button2.grid(row=2, column=2, padx=2)

    button3 = ttk.Button(demo_frame, text="Create one XML", command=generate_full_xml_file)
    button3.grid(row=2, column=3, padx=2)

    demo_frame.update_idletasks()
    demo_frame.configure(width=demo_frame.winfo_reqwidth(),
                         height=demo_frame.winfo_reqheight())

    demo_frame.grid_propagate(False)


    button2.grid_remove()
    button3.grid_remove()

    button.configure(command= lambda a=button2 ,b=button3 : add_demo_extension(a,b))





def add_demo_extension(button2, button3):

    if not button2.winfo_ismapped():
        button2.grid()
        button3.grid()
    else:
        button2.grid_remove()
        button3.grid_remove()
