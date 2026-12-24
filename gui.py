import customtkinter as ctk
import utils.i18n
utils.i18n.set_language(utils.i18n.load_preference())
utils.i18n.install(ctk)
from utils.i18n import T, t, tr
messagebox = utils.i18n.messagebox
import utils.constants
import utils.io
import utils.utils
import utils.patch
import utils.car_catalog
import utils.car_setup
import utils.speed_metric
import utils.tune_profiles
import utils.setting_help
import utils.symptoms
import utils.tire_limits

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("green")

class control_section(ctk.CTkFrame):
    first_run = True
    
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)
        self.save_dir = ''
        
        self.button_open = ctk.CTkButton(self,
                                         text="Open",
                                         command=self.button_open_callback)
        self.button_open.grid(row=0, column=0,
                              padx=20, pady=(60, 20), sticky="ew")
        
        self.button_save = ctk.CTkButton(self,
                                         text="Save",
                                         command=self.button_save_callback)
        self.button_save.grid(row=1, column=0,
                              padx=20, pady=(0, 20), sticky="ew")
        
        self.button_saveas = ctk.CTkButton(self,
                                           text="Save As...",
                                           command=self.button_saveas_callback)
        self.button_saveas.grid(row=2, column=0,
                                padx=20, pady=(0, 20), sticky="ew")
        
        self.button_apply = ctk.CTkButton(self,
                                          text="Apply Changes",
                                          command=self.button_apply_callback)
        self.button_apply.grid(row=3, column=0,
                               padx=20, pady=(0, 20), sticky="ew")
        self.button_patch = ctk.CTkButton(self,
                                          text="Patch...",
                                          command=self.button_patch_callback)
        self.button_patch.grid(row=10, column=0,
                               padx=20, pady=(0, 30), sticky="sew")
        
        # Flexible buttons
        self.button_rm_car = ctk.CTkButton(self, text="Remove Car",
                                           command=self.button_rm_car_callback)
        self.button_add_car = ctk.CTkButton(self, text="Add Car",
                                            command=self.button_add_car_callback)
        self.button_export_prst = ctk.CTkButton(self, text="Export Preset",
                                                command=self.button_export_prst_callback)
        self.button_import_prst = ctk.CTkButton(self, text="Import Preset",
                                                command=self.button_import_prst_callback)
        
        # End of buttons
        
        self.version_label = ctk.CTkLabel(self,
                                          text=f"Ver. {utils.constants.VERSION}",
                                          fg_color="transparent",
                                          text_color=("black", "white"))
        self.version_label.grid(row=8, column=0,
                                padx=20, sticky="sew")
        
        self.author_info = ctk.CTkButton(self, text="Credits",
                                        command=self.button_credits)
        self.author_info.grid(row=9, column=0,
                              padx=20, pady=(0, 20), sticky="ews")

        self.button_language = ctk.CTkButton(self, text=self.language_text(),
                                             command=self.button_language_callback)
        self.button_language.grid(row=11, column=0, padx=20, pady=(0, 20), sticky="sew")
        
        self.append_control_tooltips()
        self.grid_rowconfigure(6, weight=1)

    @staticmethod
    def language_text():
        return T("Language: {name}", name=utils.i18n.LANGUAGES[utils.i18n.language()])

    def button_language_callback(self) -> None:
        """Switch to the next interface language and refresh every text on screen."""
        utils.i18n.set_language(utils.i18n.next_language(), remember=True)
        self.button_language.configure(text=self.language_text())
        self.winfo_toplevel().refresh_language()

    # Callback for open button and initiator for loading data
    def button_open_callback(self, event=None) -> None:
        IsPathValid = utils.io.get_save_file()
        if (IsPathValid):
            self.save_dir = IsPathValid
            utils.io.sav_to_json(self.save_dir)
            utils.io.load_json()
            utils.io.check_is_player_data_complete()
            self.open_act_player_data_handler()
            self.open_act_vehicle_list_handler()
            self.open_act_player_stats_handler()
        else:
            pass
        # self.open_callback_debug()

    def button_save_callback(self, event=None) -> None:
        if (self.save_dir):
            utils.io.backup_save_file(self.save_dir)
            if not self.button_apply_callback():
                return
            # utils.io.backup_save_file(self.save_dir) # TO DO HERE
            utils.io.json_to_sav(self.save_dir)
            messagebox.showinfo("Save Complete", "All change(s) has been saved!")
        else:
            messagebox.showwarning("Warning!", "Load save file first!")

    def button_saveas_callback(self, event=None) -> None:
        saveas_dir = utils.io.set_saveas_file()
        # proceed to convert the json to sav if path exist
        if (saveas_dir):
            utils.io.backup_save_file(saveas_dir)
            if not self.button_apply_callback():
                return
            utils.io.json_to_sav(saveas_dir)
            messagebox.showinfo("Save Complete", "All change(s) has been saved!")
        else:
            pass
        
    def button_apply_callback(self) -> bool:
        # Check the vehicle setup first, so a bad value cancels everything
        id = self.vehicle_list.get_last_selected_id()
        setup = self.vehicle_setup.collect() if id != 0 else None
        if setup is not None:
            try:
                utils.car_setup.normalize_setup(setup)
            except ValueError as err:
                messagebox.showerror("Vehicle Setup", t("Nothing was applied.\n\n{err}", err=err))
                return False

        # We save the player data first
        data = self.player_data.get_entry_player_data()
        utils.io.set_player_data(data)
    
        # Afterward we save the vehicle upgrade
        id = self.vehicle_list.get_last_selected_id()
        if id != 0:
            data = self.vehicle_upgrades.get_optionMenu_edit(id)
            utils.io.set_vehicle_upgrade(data, id)
            if setup is not None:
                utils.io.set_car_setup(id, setup)
                if self.vehicle_setup.loaded_id == id:
                    self.vehicle_setup.mark_saved()
        
        # Now we refresh player stats
        self.open_act_player_stats_handler()
        return True

    def button_export_prst_callback(self) -> None:
        last_data = self.vehicle_list.get_last_selected_vehicle()
        ret = utils.io.get_vehicle_preset(last_data)
        if ret:
            messagebox.showinfo("Car Preset Exported!", t("#{id}-{name} Preset has been exported",
                                                         id=last_data[0], name=last_data[1]))

    def button_import_prst_callback(self) -> None:
        last_data = self.vehicle_list.get_last_selected_vehicle()
        ret = utils.io.set_vehicle_preset(last_data)
        self.vehicle_upgrades.get_vehicle_upgrades()
        self.vehicle_setup.load()
        if ret:
            messagebox.showinfo("Car Preset Imported!", t("Preset has been applied to #{id}-{name}",
                                                         id=last_data[0], name=last_data[1]))

    def button_credits(self) -> None:
        messagebox.showinfo("Credits", f"{utils.constants.MAIN_AUTHOR}")

    def button_rm_car_callback (self) -> None:
        last_data = self.vehicle_list.get_last_selected_vehicle()
        ret = messagebox.askyesno(t("Delete #{id} {name}", id=last_data[0], name=last_data[1]),
                                  t("Are you sure to delete #{id} {name}?", id=last_data[0], name=last_data[1]))
        if ret:
            utils.io.rm_vehicle(last_data[0])
            self.open_act_vehicle_list_handler()
            messagebox.showinfo("Car removed!", t("Car #{id} {name} has been removed",
                                                  id=last_data[0], name=last_data[1]))

    def button_add_car_callback (self) -> None:
        owned, _ = utils.io.get_car_list()
        picker = utils.utils.CarPickerDialog(
            self,
            cars=utils.car_catalog.catalog(),
            owned=owned,
            title="Select Cars",
        )
        if not picker.result:
            return

        action, codes = picker.result
        if action == "dealer":
            added = utils.io.unlock_dealer_cars(codes)
            messagebox.showinfo("Dealership",
                                t("{added} car(s) unlocked in the dealership ({already} already available).",
                                  added=added, already=len(codes) - added))
            return

        for chassis in codes:
            count = utils.io.get_player_car_count()
            count = utils.io.increment_player_car_count(count)
            utils.io.add_vehicles(count, chassis)
        self.open_act_vehicle_list_handler()
        messagebox.showinfo("New Car", t("{count} car(s) added to your garage!", count=len(codes)))
    
    def button_patch_callback(self) -> None:
        if self.save_dir:
            utils.patch.load_json_patches()
            # patch_data = utils.patch.get_save_patch_status()

            checkboxes = utils.utils.CheckboxDialog(
                self,
                title="Select Patches...",
                description="Select appropriate patches for your save game:",
                options=utils.patch_constants.PATCH_DESC,
                width=480,
                height=360,
            )

            user_patch_req = checkboxes.result
            if user_patch_req:
                # utils.patch.set_patch_value_int(user_patch_req)
                utils.patch.patch_handler(user_patch_req, utils.patch.PATCH_FUNCS)
            utils.io.load_json()
        else:
            messagebox.showwarning("Warning!", "Load save file first!")

    # ----- Wrapper and Misc methods here ----- #
    # Wrapper for Player Data (tabbed) main task displayer
    def open_act_player_data_handler(self) -> None:
        self.player_data.update_player_data()

    # Wrapper for Vehicle List main task displayer
    def open_act_vehicle_list_handler(self) -> None:
        self.vehicle_list.get_vehicle_list()

    # Wrapper for Player Stats (Righternmost) main task displayer
    def open_act_player_stats_handler(self) -> None:
        self.player_stats.get_player_data()

    def open_callback_debug(self) -> None:
        utils.io.load_json()
        utils.io.check_is_player_data_complete()
        self.open_act_player_data_handler()
        self.open_act_vehicle_list_handler()
        self.open_act_player_stats_handler()

    def append_control_tooltips(self) -> None:
        utils.utils.ToolTip(self.button_open, "(O)pen a save file... (CTRL+O)")
        utils.utils.ToolTip(self.button_save, "(S)ave current file (CTRL+S)")
        utils.utils.ToolTip(self.button_saveas, "Save current file as... (CTRL+Shift+S)")
        utils.utils.ToolTip(self.button_apply, "Apply current edit")
        utils.utils.ToolTip(self.button_rm_car, "Remove selected car from garage")
        utils.utils.ToolTip(self.button_add_car, "Add car into garage")
        utils.utils.ToolTip(self.button_export_prst, "Export current selected car preset as file")
        utils.utils.ToolTip(self.button_import_prst, "Import car preset file to current selected car")

    # Method handler for showing last selected
    def show_last_selected(self) -> None:
        last_data = self.vehicle_list.get_last_selected_vehicle()

        if (last_data[0] == 0):
            self.label_action.destroy()
            del self.last_selected_text
            self.button_action.destroy()
            self.first_run = True

        if (self.first_run == True and last_data[0] != 0):
            self.init_last_selected(last_data[0], last_data[1])
        elif (self.first_run == False and last_data[0] != 0):
            self.last_selected_text = ctk.StringVar()
            self.last_selected_text.set(f"#{last_data[0]} {last_data[1]}")
            self.button_action.configure(textvariable=self.last_selected_text)
    
    # This method used for displaying the initial, below method used for updating and control
    def init_last_selected(self, last_selected, last_name) -> None:
        self.label_action = ctk.CTkLabel(self, text="Last selected:")
        self.label_action.grid(row=6, column=0, padx=20,
                               pady=(20, 0), sticky="sew")
        self.last_selected_text = ctk.StringVar()
        self.last_selected_text.set(f"#{last_selected} {last_name}")
        self.button_action = ctk.CTkButton(self, textvariable=self.last_selected_text,
                                           width=100, state="disabled",
                                           text_color_disabled="white")
        self.button_action.grid(row=7, column=0, padx=20, pady=(10, 20), sticky="sew")
        self.first_run = False

    # Wrapper caller from main
    def show_car_rm_add(self) -> None:
        self.button_rm_car.grid(row=4, column=0,
                       padx=20, pady=(10, 20), sticky="ew")
        self.button_add_car.grid(row=5, column=0,
                       padx=20, pady=(0, 20), sticky="ew")
        
    def hide_car_rm_add(self) -> None:
        self.button_rm_car.grid_forget()
        self.button_add_car.grid_forget()
        
    def show_preset_io(self) -> None:
        self.button_export_prst.grid(row=4, column=0,
                       padx=20, pady=(10, 20), sticky="ew")
        self.button_import_prst.grid(row=5, column=0,
                       padx=20, pady=(0, 20), sticky="ew")
    
    def hide_preset_io(self) -> None:
        self.button_export_prst.grid_forget()
        self.button_import_prst.grid_forget()

class tabs_section(ctk.CTkFrame):
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_columnconfigure(0, weight=1)


class player_data_tab(ctk.CTkFrame):
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)

        self.grid(row=0, column=0, sticky="nsew")
        
    # For deconstruct widgets
    def clean_player_data(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()
        del self.player_data
    
    def update_player_data(self) -> None:
        FLAG = utils.io.PLAYER_DATA_FLAG.R
        self.player_data = utils.io.get_player_data(FLAG)
        
        self.grid_columnconfigure(0, weight=1)
        self.entries = []
        self.labels = []
        
        for i, field in enumerate(utils.constants.PLAYER_STRINGS, start=0):  # Start from row 1
            self.label = ctk.CTkLabel(self, text=field + ":")
            self.label.grid(row=i, column=0, padx=10,
                            pady=(5,0), sticky="w")
            
            if i in {0, 1, 2, 8}:
                self.entry = ctk.CTkEntry(self, width=200,
                                          placeholder_text=f"{self.player_data[i]:,}")
            else:
                self.entry = ctk.CTkEntry(self, width=200,
                                          placeholder_text=self.player_data[i])
            self.entry.grid(row=i, column=1, padx=(20,0),
                            pady=(5,0), sticky="e")
            
            self.entries.append(self.entry)
            self.labels.append(self.label)
            
        self.append_player_data_tooltips()

    def get_entry_player_data(self) -> list:
        value = []

        # This one handy for checking whether it's empty or not for later
        checker = 0
        for i, entry in enumerate(self.entries):
            temp_value = entry.get()
            if ',' in temp_value or '.' in temp_value and i != 8:
                temp_value = temp_value.replace(',', '') \
                                       .replace('.', '')
                value.append(temp_value)
            else:
                temp_value = temp_value.replace(',', '')
                value.append(temp_value)
            checker += value[i].__sizeof__()

        value.append(checker)
        return value
    
    def get_org_player_data(self) -> list[int | float]:
        return self.player_data
    
    def append_player_data_tooltips(self) -> None:
        for i, player_tooltips in enumerate(utils.constants.STR_TT_PLYR_CONST):
            utils.utils.ToolTip(self.entries[i], player_tooltips)
            utils.utils.ToolTip(self.labels[i], player_tooltips)

class vehicle_list_tab(ctk.CTkScrollableFrame):
    # variable to store the buttons
    buttons = []
    selected_button = None
    identifiers = None

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.grid(row=0, column=0, sticky="nsew")
        master.grid_columnconfigure(0, weight=1)
        master.grid_rowconfigure(0, weight=1)

        # Label and Entry placeholder
        self.equipped_car = ctk.CTkLabel(self, text="Load Save File First!")
        self.equipped_car.grid(row=0, column=0, padx=10, pady=(5,0), sticky="ew")
    
    # For deconstruct placeholder label and previous entries
    def clean_widget(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()
        self.buttons = []
    
    # Method to request vehicle data and display the list to the GUI element
    def get_vehicle_list(self) -> None:
        self.clean_widget()
        self.car_names, self.car_ids = utils.io.get_car_list()

        # We make tuple out of car_names, and car_ids
        identifiers = list(zip(self.car_names, self.car_ids))

        # We displaying the GUI element here
        for idx, (self.car_names, self.car_ids) in enumerate(identifiers):
            button = ctk.CTkButton(self, text=f"#{self.car_ids} {self.car_names}",
                                   fg_color="transparent", width=240,
                                   text_color=[("#000000"),("#ffffff")],
                                   font=ctk.CTkFont("Arial", 14), border_width=2,
                                   border_color=ctk.ThemeManager.theme["CTkButton"]["fg_color"],
                                   command=lambda b=idx, id=self.car_ids,
                                   name=self.car_names: self.button_callback(b, id, name))
            button.pack(pady=6)
            self.buttons.append(button)
        if hasattr(self, "vehicle_setup"):
            self.vehicle_setup.sync_selector()

    # Button callback to check last selected vehicle ids
    def button_callback(self, button, id, name) -> None:
        self.last_car_id = id
        self.last_car_name = name

        # If a button is already selected, reset its color
        if (self.selected_button == button):
            # Deselect
            self.buttons[self.selected_button].configure(fg_color="transparent")
            self.selected_button = None
            self.last_car_id = 0
            self.last_car_name = "None"
        else:
            try:
                self.buttons[self.selected_button].configure(fg_color="transparent")
            except:
                self.selected_button = None
                pass
            
            self.buttons[button].configure(fg_color=ctk.ThemeManager.theme["CTkButton"]["fg_color"])  # Change to your desired highlight color
            self.selected_button = button

        # Update UI element in Control frame, and Vehicle Upgrades attribute
        self.control_frame.show_last_selected()
        self.vehicle_upgrades.get_vehicle_upgrades()
        self.vehicle_setup.load()
        
        # Print the button's unique ID to the console
        # print(f"Button clicked: ID {id}")

    # Getter for selected car id and chassic code
    def get_last_selected_vehicle(self) -> list[str | int]:
        return list((self.last_car_id, self.last_car_name))
    
    # Getter for selected car id only!
    def get_last_selected_id(self) -> int:
        try:
            self.last_car_id
        except AttributeError:
            self.last_car_id = 0  # We print 0 to identify that we haven't selected the car
        
        return self.last_car_id    

class vehicle_upgrade_tab(ctk.CTkFrame):
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)

        self.grid(row=0, column=0, sticky="nsew")
        master.grid_columnconfigure(0, weight=1)
        master.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

    def clean_widget(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

    # Wrapper method for external class usage
    def get_vehicle_upgrades(self) -> None:
        id = self.vehicle_list.get_last_selected_id()
        if (id != 0):
            data = utils.io.get_selected_car_upgrades(id)
            self.clean_widget()
            self.levels = []
            self.set_vehicle_upgrades(data)
        elif (id == 0):
            self.clean_widget()
    
    # Getter for current OptionMenu values
    def get_optionMenu_edit(self, id) -> list:
        # First we check whether user has selected car or not
        if (id != 0):
            data = []
            # We get the levels var to get each OptionMenu values
            for i, option_menu in enumerate(self.levels):
                value = option_menu.get()
                if i == 15: # Input sanitation for mileages
                    value = value.replace(',', '')
                data.append(value)

            return data

    # This method used for displaying to GUI element
    def set_vehicle_upgrades(self, data) -> None:
        # Loop to create Labels and OptionMenus
        width=200
        for i, field in enumerate(utils.constants.UPGRADES_STRINGS):
            self.label = ctk.CTkLabel(self, text=field)
            self.label.grid(row=i, column=0, padx=10, pady=5, sticky="w")

        # Dynamically set the value based off data from JSON; need several ifs
            if i in range(0,3):
                # Chassis code, Engine Swap, Aura
                self.option_menu = ctk.CTkEntry(self, width=width, placeholder_text=data[i])
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")

            elif i == 3:
                # Engine PU
                self.option_var = ctk.StringVar(value=utils.constants.LEVEL_STRINGS[data[i]])
                self.option_menu = ctk.CTkOptionMenu(self, width=width,
                                                     values=utils.constants.LEVEL_STRINGS,
                                                     variable=self.option_var)
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")
            
            elif i in {4,5}:
                # Intake, Exhaust
                self.option_var = ctk.StringVar(value=utils.constants.LEVEL_STRINGS[data[i]])
                self.option_menu = ctk.CTkOptionMenu(self, width=width,
                                                     values=utils.constants.LEVEL_EXH_INTK,
                                                     variable=self.option_var)
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")
            
            elif i in range(6, 13):
                # Most of Handling
                self.option_var = ctk.StringVar(value=utils.constants.LEVEL_STRINGS[data[i]])
                self.option_menu = ctk.CTkOptionMenu(self, width=width,
                                                     values=utils.constants.LEVEL_HANDLINGS,
                                                     variable=self.option_var)
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")
            
            elif i in {13, 14}:
                # LSD and Nitro
                self.option_var = ctk.StringVar(value=utils.constants.LEVEL_STRINGS[data[i]])
                self.option_menu = ctk.CTkOptionMenu(self, width=width,
                                                     values=utils.constants.LEVEL_MISC,
                                                     variable=self.option_var)
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")
            
            elif i == 15:
                # Car' mileage entry
                self.option_menu = ctk.CTkEntry(self, width=width, placeholder_text=data[i])
                self.option_menu.grid(row=i, column=1, padx=10, pady=(5,0), sticky="e")
            
            # Store OptionMenu selections (for later)
            self.levels.append(self.option_menu)
        self.append_veh_up_tooltip()
    
    def append_veh_up_tooltip(self) -> None:
        utils.utils.ToolTip(self.levels[0], "Vehicle's Chassis Code/ID. Used for body swap.\n"
                                           "Check repository wiki for valid internal IDs/Chassis code.")
        utils.utils.ToolTip(self.levels[1], "Vehicle's Engine.\n"
                                           "To revert into original Engine, rename it as None, or same as Chassis code.\n"
                                           "Check repository wiki for valid Engine code.")
        utils.utils.ToolTip(self.levels[2], "Vehicle's Aura.\n"
                                           "Check repository wiki for valid Aura ID.")
        utils.utils.ToolTip(self.levels[15], "Your vehicle mileages.\n"
                                            "Should write the decimal using period/dot (.)")
        
def _widget_bg(widget) -> str:
    """Background colour a transparent widget is drawn on (for plain canvases)."""
    node = widget
    while node is not None:
        try:
            color = node.cget("fg_color")
        except Exception:
            color = None
        if color not in (None, "transparent"):
            if isinstance(color, (tuple, list)):
                return color[0] if ctk.get_appearance_mode() == "Light" else color[1]
            return color
        node = getattr(node, "master", None)
    return "#dbdbdb"


class RangeSlider(ctk.CTkCanvas):
    """Slider that marks a recommended band, like the gear ratio sliders of the game.

    The band is only a visual hint (as in the game): the handle turns orange outside of it.
    """
    PAD = 9

    def __init__(self, master, lo: float, hi: float, band=None, width: int = 110, command=None):
        super().__init__(master, width=width, height=24, bg=_widget_bg(master),
                         highlightthickness=0, bd=0)
        self.lo, self.hi, self.band, self.command = lo, hi, band, command
        self.value = lo
        accent = ctk.ThemeManager.theme["CTkButton"]["fg_color"]
        self.accent = accent[0] if ctk.get_appearance_mode() == "Light" else accent[1]
        self.bind("<Button-1>", self._drag)
        self.bind("<B1-Motion>", self._drag)
        self.bind("<Configure>", lambda _e: self._draw())
        self._draw()

    def _x(self, v: float) -> float:
        w = max(self.winfo_width(), int(self.cget("width")))
        return self.PAD + (v - self.lo) / (self.hi - self.lo) * (w - 2 * self.PAD)

    def set(self, v: float) -> None:
        self.value = min(max(v, self.lo), self.hi)
        self._draw()

    def _drag(self, event) -> None:
        w = max(self.winfo_width(), int(self.cget("width")))
        frac = (event.x - self.PAD) / max(w - 2 * self.PAD, 1)
        v = round(self.lo + min(max(frac, 0.0), 1.0) * (self.hi - self.lo), 3)
        self.value = v
        self._draw()
        if self.command:
            self.command(v)

    def _draw(self) -> None:
        self.delete("all")
        w = max(self.winfo_width(), int(self.cget("width")))
        self.create_line(self.PAD, 12, w - self.PAD, 12, width=4, fill="#9a9a9a", capstyle="round")
        outside = False
        if self.band:
            b0, b1 = self._x(self.band[0]), self._x(self.band[1])
            self.create_rectangle(b0, 8, b1, 16, fill="#8fdcb9", outline="")
            outside = not (self.band[0] - 1e-9 <= self.value <= self.band[1] + 1e-9)
        x = self._x(self.value)
        self.create_oval(x - 7, 5, x + 7, 19, fill="#e0a030" if outside else self.accent, outline="")


def _plain_number(value) -> str:
    f = float(value)
    return str(int(f)) if f.is_integer() else f"{f:g}"


class MenuVar:
    """Stands in for a form variable whose widget shows a different text than the save holds.

    ``get()`` returns the save's text and ``set()`` takes it, so profiles, suggestions and saving
    keep working with the save's numbers while the widget shows the game's menu values.
    """

    def __init__(self, display, to_save, to_menu) -> None:
        self.display = display
        self._to_save = to_save
        self._to_menu = to_menu

    def get(self) -> str:
        return self._to_save(self.display.get())

    def set(self, raw) -> None:
        self.display.set(self._to_menu(raw))

    def trace_add(self, mode, callback):
        return self.display.trace_add(mode, callback)


def _scaled_var(display, scale: int) -> MenuVar:
    def to_save(text):
        try:
            return _plain_number(float(str(text).replace(",", ".")) * scale)
        except ValueError:
            return str(text)

    def to_menu(raw):
        try:
            return _plain_number(float(str(raw).replace(",", ".")) / scale)
        except ValueError:
            return str(raw)

    return MenuVar(display, to_save, to_menu)


def _on_off_var(display) -> MenuVar:
    def to_save(text):
        return "1" if str(text).upper() == "ON" else "0"

    def to_menu(raw):
        try:
            return "ON" if float(str(raw).replace(",", ".")) != 0 else "OFF"
        except ValueError:
            return "OFF"

    return MenuVar(display, to_save, to_menu)


class vehicle_setup_tab(ctk.CTkScrollableFrame):
    """Per-car setup: plate, paint, suspension, gearing, tires and brakes."""

    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)

        # Car selector, pinned above the scrolling form
        self.selector_bar = ctk.CTkFrame(master, fg_color="transparent")
        self.selector_bar.grid(row=0, column=0, sticky="ew", padx=2, pady=(0, 4))
        ctk.CTkLabel(self.selector_bar, text="Vehicle").pack(side="left", padx=(6, 6))
        ctk.CTkButton(self.selector_bar, text="<", width=28,
                      command=lambda: self._step_car(-1)).pack(side="left", padx=(0, 4))
        self.selector_var = ctk.StringVar(value="")
        self.selector = ctk.CTkComboBox(self.selector_bar, values=[], variable=self.selector_var,
                                        state="readonly", command=self._on_select_car)
        self.selector.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(self.selector_bar, text=">", width=28,
                      command=lambda: self._step_car(1)).pack(side="left", padx=(4, 6))
        self._selector_cars = []

        self.grid(row=1, column=0, sticky="nsew")
        master.grid_columnconfigure(0, weight=1)
        master.grid_rowconfigure(0, weight=0)
        master.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.loaded_id = 0
        self.vars = {}
        self._wrap_labels = []
        self._wrap_job = None
        self.bind("<Configure>", lambda _e: self._schedule_wrap(), add="+")
        self.show_message("Select a car in 'Vehicles List' first.")

    # ----- Vehicle selector -----
    def sync_selector(self) -> None:
        """Refresh the list of garage cars and show the one that is selected."""
        try:
            names, ids = utils.io.get_car_list()
        except Exception:
            names, ids = [], []
        self._selector_cars = list(zip(ids, names))
        labels = [f"#{i} {n}" for i, n in self._selector_cars]
        self.selector.configure(values=labels)
        current = self.vehicle_list.get_last_selected_id() if hasattr(self, "vehicle_list") else 0
        match = [l for (i, _), l in zip(self._selector_cars, labels) if i == current]
        self.selector_var.set(match[0] if match else (tr("Select a car") if labels else tr("Open a save first")))

    def _select_car_index(self, idx: int) -> None:
        if not 0 <= idx < len(self._selector_cars):
            return
        car_id, name = self._selector_cars[idx]
        if car_id == self.vehicle_list.get_last_selected_id():
            return
        # Same path as clicking the car in 'Vehicles List' (updates every tab)
        self.vehicle_list.button_callback(idx, car_id, name)

    def _on_select_car(self, label: str) -> None:
        labels = [f"#{i} {n}" for i, n in self._selector_cars]
        if label in labels:
            self._select_car_index(labels.index(label))

    def _step_car(self, delta: int) -> None:
        if not self._selector_cars:
            return
        current = self.vehicle_list.get_last_selected_id()
        ids = [i for i, _ in self._selector_cars]
        idx = ids.index(current) + delta if current in ids else 0
        self._select_car_index(idx % len(ids))

    def clean_widget(self) -> None:
        if getattr(self, "_opt_job", None):
            self._opt_job["cancel"] = True
            self._opt_job = None
        for widget in self.winfo_children():
            widget.destroy()
        self.vars = {}
        self._wrap_labels = []
        self.loaded_id = 0

    def _autowrap(self, label, margin: int = 70, minimum: int = 260):
        """Make a long text wrap at the width the window really has, not at a fixed size."""
        self._wrap_labels.append((label, margin, minimum))
        label.after(30, self._refit_wraps)
        return label

    def _schedule_wrap(self) -> None:
        if self._wrap_job is None:
            self._wrap_job = self.after(40, self._refit_wraps)

    def _refit_wraps(self) -> None:
        self._wrap_job = None
        width = self.winfo_width()
        if width <= 1:
            return
        for label, margin, minimum in list(self._wrap_labels):
            try:
                target = max(minimum, width - margin)
                if int(label.cget("wraplength")) != target:
                    label.configure(wraplength=target)
            except Exception:       # the label was destroyed by a reload
                pass

    def show_message(self, text: str) -> None:
        self.clean_widget()
        self.sync_selector()
        ctk.CTkLabel(self, text=text).grid(row=0, column=0, columnspan=2, padx=10, pady=10)

    # ----- Building blocks -----
    def _section(self, title: str) -> None:
        self._row += 1
        ctk.CTkLabel(self, text=title, font=ctk.CTkFont(weight="bold")).grid(
            row=self._row, column=0, columnspan=2, padx=10, pady=(14, 2), sticky="w")

    def _entry(self, name: str, label: str, value, width: int = 120) -> ctk.StringVar:
        self._row += 1
        lbl = ctk.CTkLabel(self, text=label, wraplength=150, justify="left")
        lbl.grid(row=self._row, column=0, padx=10, pady=3, sticky="w")
        var = ctk.StringVar(value=str(value))
        entry = ctk.CTkEntry(self, textvariable=var, width=width)
        entry.grid(row=self._row, column=1, padx=10, pady=3, sticky="e")
        self._attach_help(name, lbl, entry)
        self.vars[name] = var
        return var

    def _reverse_row(self, value) -> None:
        """Reverse ratio with the speed it reaches at the redline, aligned with the forward gears."""
        self._row += 1
        lbl = ctk.CTkLabel(self, text=T("Reverse gear"), wraplength=150, justify="left")
        lbl.grid(row=self._row, column=0, padx=10, pady=3, sticky="w")
        holder = ctk.CTkFrame(self, fg_color="transparent")
        holder.grid(row=self._row, column=1, padx=10, pady=3, sticky="e")
        var = ctk.StringVar(value=str(value))
        entry = ctk.CTkEntry(holder, textvariable=var, width=54)
        entry.pack(side="left")
        self._reverse_speed_var = ctk.StringVar(value="")
        ctk.CTkLabel(holder, textvariable=self._reverse_speed_var, width=62, anchor="e").pack(
            side="left", padx=(4, 0))
        self._attach_help("reverse", lbl, entry)
        self.vars["reverse"] = var

    def _attach_help(self, name: str, *widgets) -> None:
        """Hover explanation of a field (see utils/setting_help.py); labels of ignored fields turn gray."""
        found = utils.setting_help.help_for(name)
        if found is None:
            return
        status, _ = found
        if status:
            widgets[0].configure(text_color="gray")
        current = lambda n=name: utils.setting_help.help_for(n)[1]   # re-read each time: follows the language
        for w in widgets:
            utils.utils.ToolTip(w, current)

    def _ratio_row(self, name: str, label: str, value, lo: float, hi: float,
                   band=None, speed: bool = False) -> None:
        """Gear ratio with -/+ buttons and a slider, like the game's tune screen (step 0.001)."""
        self._row += 1
        lbl = ctk.CTkLabel(self, text=label, wraplength=150, justify="left")
        lbl.grid(row=self._row, column=0, padx=10, pady=3, sticky="w")
        holder = ctk.CTkFrame(self, fg_color="transparent")
        holder.grid(row=self._row, column=1, padx=10, pady=3, sticky="e")
        var = ctk.StringVar(value=str(value))
        busy = [False]

        def number():
            try:
                return float(var.get().replace(",", "."))
            except ValueError:
                return None

        def on_slide(v):
            busy[0] = True
            var.set(f"{v:.3f}")
            busy[0] = False

        def on_text(*_):
            v = number()
            if v is not None and not busy[0]:
                slider.set(min(max(v, lo), hi))

        def bump(delta):
            v = number()
            v = lo if v is None else v
            var.set(f"{round(min(max(v + delta, lo), hi), 3):.3f}")

        def hold_button(text, delta):
            btn = ctk.CTkButton(holder, text=text, width=22, height=24, command=None)
            job = [None]

            def stop(_e=None):
                if job[0] is not None:
                    btn.after_cancel(job[0])
                    job[0] = None

            count = [0]

            def repeat():
                # Holding the button speeds up: x1, then x5, then x20
                count[0] += 1
                bump(delta * (1 if count[0] < 15 else 5 if count[0] < 40 else 20))
                job[0] = btn.after(45, repeat)

            def press(_e):
                stop()
                count[0] = 0
                bump(delta)
                job[0] = btn.after(400, repeat)

            btn.bind("<ButtonPress-1>", press, add="+")
            btn.bind("<ButtonRelease-1>", stop, add="+")
            btn.bind("<Leave>", stop, add="+")
            return btn

        hold_button("-", -0.001).pack(side="left")
        slider = RangeSlider(holder, lo, hi, band=band, width=84, command=on_slide)
        slider.pack(side="left", padx=4)
        hold_button("+", 0.001).pack(side="left", padx=(0, 4))
        ratio_entry = ctk.CTkEntry(holder, textvariable=var, width=54)
        ratio_entry.pack(side="left")
        self._attach_help(name, lbl, ratio_entry)
        if speed:
            speed_var = ctk.StringVar(value="")
            label_w = ctk.CTkLabel(holder, textvariable=speed_var, width=62, anchor="e")
            label_w.pack(side="left", padx=(4, 0))
            self._speed_vars[name] = (speed_var, label_w)
        else:
            ctk.CTkLabel(holder, text="", width=62).pack(side="left", padx=(4, 0))   # keep rows aligned
        start = number()
        slider.set(min(max(start, lo), hi) if start is not None else lo)
        var.trace_add("write", on_text)
        self.vars[name] = var

    def _option(self, name: str, label: str, values, value, width: int = 160) -> None:
        self._row += 1
        lbl = ctk.CTkLabel(self, text=label, wraplength=150, justify="left")
        lbl.grid(row=self._row, column=0, padx=10, pady=3, sticky="w")
        var = ctk.StringVar(value=str(value))
        combo = ctk.CTkComboBox(self, values=[str(v) for v in values], variable=var, width=width,
                                state="readonly")
        combo.grid(row=self._row, column=1, padx=10, pady=3, sticky="e")
        self._attach_help(name, lbl, combo)
        self.vars[name] = var
        return combo

    def _menu(self, name: str, label: str, values, raw, kind: str = "", scale: int = 1,
              width: int = 120):
        """Pulldown with the values the game's menu offers. ``raw`` is the save's value; the form variable
        keeps returning save values (see MenuVar). kind "onoff" shows OFF / ON, scale divides like the game."""
        self._row += 1
        lbl = ctk.CTkLabel(self, text=label, wraplength=150, justify="left")
        lbl.grid(row=self._row, column=0, padx=10, pady=3, sticky="w")
        display = ctk.StringVar()
        var = _on_off_var(display) if kind == "onoff" else _scaled_var(display, scale)
        var.set(raw)
        combo = ctk.CTkComboBox(self, values=[str(v) for v in values], variable=display, width=width,
                                state="readonly")
        combo.grid(row=self._row, column=1, padx=10, pady=3, sticky="e")
        self._attach_help(name, lbl, combo)
        self.vars[name] = var
        return combo

    def _tire_size_rows(self, side: str, lim: dict, tire: dict) -> None:
        """Width, rim and aspect ratio of one axle as pulldowns with the sizes the game allows."""
        tl = utils.tire_limits
        cs = utils.car_setup
        title = side.title()
        width0, inch0, aspect0 = int(tire["Width_0"]), int(tire["Inchi_0"]), int(tire["AspectRatio_0"])
        self._option(f"tire_{side}_Width_0", T(f"{title} width"), tl.width_options(lim, width0),
                     width0, width=120)
        aspect_combo = self._option(f"tire_{side}_AspectRatio_0", T(f"{title} aspect ratio"),
                                    sorted({aspect0, tl.aspect_for(lim, width0, inch0)}), aspect0, width=120)
        self._option(f"tire_{side}_Inchi_0", T(f"{title} rim (inch)"), tl.inch_options(lim, inch0),
                     inch0, width=120)
        self._option(f"tire_{side}_Pulling_0", T(f"{title} pulling"),
                     range(cs.PULLING_RANGE[0], cs.PULLING_RANGE[1] + 1), tire["Pulling_0"], width=120)
        width_var, inch_var = self.vars[f"tire_{side}_Width_0"], self.vars[f"tire_{side}_Inchi_0"]
        aspect_var = self.vars[f"tire_{side}_AspectRatio_0"]

        def size_changed(*_):
            try:
                w, i = int(width_var.get()), int(inch_var.get())
            except ValueError:
                return
            aspect = tl.aspect_for(lim, w, i)             # the game keeps the stock outer radius
            aspect_combo.configure(values=[str(aspect)])
            aspect_var.set(str(aspect))
            self._rotor_follow(side, i)

        width_var.trace_add("write", size_changed)
        inch_var.trace_add("write", size_changed)

    def _rotor_follow(self, side: str, inch: int) -> None:
        """The rotor scale the game allows depends on the rim: refresh the list and keep the value inside."""
        info = getattr(self, "_rotor_menus", {}).get(side)
        if not info:
            return
        lim, combo, var = info
        low, high = utils.tire_limits.rotor_range(lim, inch)
        combo.configure(values=[str(v) for v in range(low, high + 1)])
        try:
            current = int(var.get())
        except ValueError:
            return
        if not low <= current <= high:
            var.set(str(min(max(current, low), high)))

    def _switch(self, name: str, label: str, value: bool) -> None:
        self._row += 1
        var = ctk.BooleanVar(value=bool(value))
        ctk.CTkSwitch(self, text=label, variable=var).grid(
            row=self._row, column=0, columnspan=2, padx=10, pady=3, sticky="w")
        self.vars[name] = var

    def _color(self, name: str, label: str, value: str) -> None:
        self._row += 1
        ctk.CTkLabel(self, text=label, wraplength=150, justify="left").grid(
            row=self._row, column=0, padx=10, pady=3, sticky="w")
        holder = ctk.CTkFrame(self, fg_color="transparent")
        holder.grid(row=self._row, column=1, padx=10, pady=3, sticky="e")
        var = ctk.StringVar(value=value)
        swatch = ctk.CTkLabel(holder, text="", width=28, height=22, corner_radius=4, fg_color=value)
        swatch.pack(side="left", padx=(0, 6))
        ctk.CTkEntry(holder, textvariable=var, width=90).pack(side="left", padx=(0, 6))

        def refresh(*_):
            text = var.get().strip()
            if len(text) == 7 and text.startswith("#"):
                try:
                    swatch.configure(fg_color=text)
                except Exception:
                    pass

        def pick():
            from tkinter import colorchooser
            chosen = colorchooser.askcolor(color=var.get(), title=label)[1]
            if chosen:
                var.set(chosen)

        var.trace_add("write", refresh)
        ctk.CTkButton(holder, text="Pick", width=46, command=pick).pack(side="left")
        self.vars[name] = var

    # ----- Estimated performance (same maths as the game's tune screen) -----
    def _performance_panel(self, gear_count: int) -> None:
        self._perf_gear_count = gear_count
        self._row += 1
        self._perf_var = ctk.StringVar(value="")
        self._metric_var = ctk.StringVar(value="")
        self._marker_var = ctk.StringVar(value="")
        perf = ctk.CTkFrame(self, fg_color="transparent")
        perf.grid(row=self._row, column=0, columnspan=2, padx=10, pady=(6, 2), sticky="w")
        ctk.CTkLabel(perf, text="Estimated performance", anchor="w",
                     font=ctk.CTkFont(family="Consolas", size=15, weight="bold")).pack(anchor="w")
        metric_row = ctk.CTkFrame(perf, fg_color="transparent")
        metric_row.pack(anchor="w", padx=(18, 0))
        ctk.CTkLabel(metric_row, textvariable=self._metric_var, anchor="w",
                     font=ctk.CTkFont(family="Consolas", size=16, weight="bold")).pack(side="left")
        self._marker_label = ctk.CTkLabel(metric_row, textvariable=self._marker_var, anchor="w",
                                          font=ctk.CTkFont(family="Consolas", size=16, weight="bold"))
        self._marker_label.pack(side="left", padx=(10, 0))
        perf_label = ctk.CTkLabel(perf, textvariable=self._perf_var, justify="left", anchor="w",
                                  wraplength=430, font=ctk.CTkFont(family="Consolas", size=14))
        perf_label.pack(anchor="w")
        self._autowrap(perf_label, margin=34)
        self._row += 1
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.grid(row=self._row, column=0, columnspan=2, padx=10, pady=(2, 2), sticky="w")
        self.opt_button = ctk.CTkButton(bar, text="Find best gear ratios", width=150,
                                        command=self._optimize_clicked)
        self.opt_button.pack(side="top", anchor="w")
        self.opt_ideal = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(bar, text="Stay in recommended range", variable=self.opt_ideal).pack(
            side="top", anchor="w", pady=(6, 0))
        self.opt_balanced = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(bar, text="Balanced (even steps, good launch)", variable=self.opt_balanced,
                      command=self._update_first_gear_state).pack(side="top", anchor="w", pady=(6, 0))
        self.opt_auto_first = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(bar, text="Auto 1st gear from tire grip", variable=self.opt_auto_first,
                      command=self._update_first_gear_state).pack(side="top", anchor="w", pady=(6, 0))
        launch = ctk.CTkFrame(bar, fg_color="transparent")
        launch.pack(side="top", anchor="w", pady=(6, 0))
        ctk.CTkLabel(launch, text="1st gear top speed (km/h):").pack(side="left")
        self.opt_lo = ctk.StringVar(value="85")
        self.opt_hi = ctk.StringVar(value="90")
        self.opt_lo_entry = ctk.CTkEntry(launch, textvariable=self.opt_lo, width=46)
        self.opt_lo_entry.pack(side="left", padx=(6, 2))
        ctk.CTkLabel(launch, text="to").pack(side="left")
        self.opt_hi_entry = ctk.CTkEntry(launch, textvariable=self.opt_hi, width=46)
        self.opt_hi_entry.pack(side="left", padx=(2, 0))
        self._entry_text_color = self.opt_lo_entry.cget("text_color")
        self.opt_first_hint = ctk.CTkLabel(launch, text="", text_color="gray")
        self.opt_first_hint.pack(side="left", padx=(8, 0))
        self._update_first_gear_state()
        cap = ctk.CTkFrame(bar, fg_color="transparent")
        cap.pack(side="top", anchor="w", pady=(6, 0))
        ctk.CTkLabel(cap, text="Max Speed Metric (empty = no limit):").pack(side="left")
        self.opt_cap = ctk.StringVar(value="")
        ctk.CTkEntry(cap, textvariable=self.opt_cap, width=64).pack(side="left", padx=(6, 0))
        self.opt_cap.trace_add("write", lambda *_: self._update_performance())
        roll = ctk.CTkFrame(bar, fg_color="transparent")
        roll.pack(side="top", anchor="w", pady=(6, 0))
        ctk.CTkLabel(roll, text="Rolling start speed (km/h):").pack(side="left")
        self.opt_start = ctk.StringVar(value=str(int(utils.speed_metric.ROLLING_START_KMH)))
        ctk.CTkEntry(roll, textvariable=self.opt_start, width=46).pack(side="left", padx=(6, 0))
        self._row += 1
        self.opt_status = ctk.StringVar(value="")
        status_label = ctk.CTkLabel(self, textvariable=self.opt_status, justify="left", anchor="w",
                                    text_color="gray", wraplength=400)
        status_label.grid(row=self._row, column=0, columnspan=2, padx=10, pady=(0, 4), sticky="w")
        self._autowrap(status_label, margin=34)
        self._opt_job = None
        for name in [f"gear{i}" for i in range(1, gear_count + 1)] + ["final", "reverse"]:
            self.vars[name].trace_add("write", lambda *_: self._update_performance())
        self._update_performance()

    def _update_first_gear_state(self) -> None:
        """The manual 1st gear speeds only count in balanced mode with the automatic 1st gear off."""
        if not self.opt_balanced.get():
            hint = "(not used)"
        elif self.opt_auto_first.get():
            hint = "(automatic)"
        else:
            hint = ""
        for entry in (self.opt_lo_entry, self.opt_hi_entry):
            entry.configure(state="disabled" if hint else "normal",
                            text_color="gray" if hint else self._entry_text_color)
        self.opt_first_hint.configure(text=hint)

    def _metric_cap(self):
        """Speed Metric limit typed by the user: a number, None when empty, False when invalid."""
        text = self.opt_cap.get().strip().replace(",", ".")
        if not text:
            return None
        try:
            value = float(text)
            return value if value > 0 else False
        except ValueError:
            return False

    def _current_ratios(self):
        ratios = [float(self.vars[f"gear{i}"].get().replace(",", "."))
                  for i in range(1, self._perf_gear_count + 1)]
        return ratios, float(self.vars["final"].get().replace(",", "."))

    def _current_grip_setup(self) -> dict:
        front_type = self.vars["tire_front_type"].get() if "tire_front_type" in self.vars else "Medium"
        rear_type = self.vars["tire_rear_type"].get() if "tire_rear_type" in self.vars else "Medium"
        tcs = True
        if "set_TCS" in self.vars:
            try:
                tcs = int(str(self.vars["set_TCS"].get()).strip()) != 0
            except ValueError:
                tcs = True
        tq_bal = None
        if "set_TorqueBalane" in self.vars:
            try:
                tq_bal = float(str(self.vars["set_TorqueBalane"].get()).strip().replace(",", "."))
            except ValueError:
                tq_bal = None
        return {
            "front_tire_type": front_type,
            "rear_tire_type": rear_type,
            "tcs": tcs,
            "torque_balance": tq_bal,
        }

    def _optimize_clicked(self) -> None:
        import threading
        sm = utils.speed_metric
        info = self._perf_info
        if self._opt_job is not None:
            self._opt_job["cancel"] = True      # second click cancels
            return
        if info is None or info["swapped"] or not sm.has_car(info["code"]):
            self.opt_status.set(tr("Not available for this car."))
            return
        try:
            ratios, final = self._current_ratios()
        except ValueError:
            self.opt_status.set(tr("Type valid numbers in the gear fields first."))
            return
        balanced = self.opt_balanced.get()
        try:
            start_v = float(self.opt_start.get().replace(",", "."))
            if not 0 <= start_v < 150:
                raise ValueError
            if self.opt_auto_first.get() or not balanced:
                first_window = None             # the manual speeds are not used (their fields are disabled)
            else:
                lo_v, hi_v = float(self.opt_lo.get().replace(",", ".")), float(self.opt_hi.get().replace(",", "."))
                if not 0 < lo_v <= hi_v:
                    raise ValueError
                first_window = (lo_v, hi_v)
        except ValueError:
            self.opt_status.set(tr("Check the 1st gear speeds (lowest first) and the rolling start speed (below 150)."))
            return
        cap = self._metric_cap()
        if cap is False:
            self.opt_status.set(tr("Max Speed Metric: type a number, or leave it empty for no limit."))
            return
        grip_setup = self._current_grip_setup()
        before = sm.compute(info["code"], info["levels"], ratios, final, setup=grip_setup)
        job = {"cancel": False, "result": None, "id": self.loaded_id,
               "before": before["speed_metric"] if before else None, "cap": cap}
        self._opt_job = job
        self.opt_button.configure(text="Cancel")
        self.opt_status.set(tr("Searching... (a few seconds)"))
        within = self.opt_ideal.get()

        def work():
            try:
                found = sm.optimize(info["code"], info["levels"], ratios, final,
                                    within_ideal=within, cancel=lambda: job["cancel"],
                                    balanced=balanced, first_gear_kmh=first_window,
                                    start_kmh=start_v, max_metric=cap, setup=grip_setup)
                if found is not None and balanced:
                    job["launch"] = (start_v,
                                     sm.launch_time(info["code"], info["levels"], ratios, final, start_v, grip_setup),
                                     sm.launch_time(info["code"], info["levels"], found["gears"], found["final"],
                                                    start_v, grip_setup))
                job["result"] = found if found is not None else ValueError("no gears fit these rules")
            except Exception as err:
                job["result"] = err

        threading.Thread(target=work, daemon=True).start()
        self.after(200, self._poll_optimize)

    def _poll_optimize(self) -> None:
        job = self._opt_job
        if job is None:
            return
        if job["result"] is None:
            self.after(200, self._poll_optimize)
            return
        self._opt_job = None
        result = job["result"]
        if job["id"] != self.loaded_id or not self.winfo_exists():
            return                                  # another car was opened meanwhile
        self.opt_button.configure(text="Find best gear ratios")
        if isinstance(result, Exception) or result is None:
            self.opt_status.set(tr("Could not find gears that fit these rules. Try a wider 1st gear "
                                   "speed range or turn off 'Stay in recommended range'."))
            return
        after = result["result"]["speed_metric"]
        start_v, launch_before, launch_after = job.get("launch") or (None, None, None)
        lower = job["before"] is not None and after < job["before"] - 0.005
        # Balanced mode looks for a good launch, so it may trade Speed Metric for a clearly faster one
        faster_launch = launch_after is not None and (launch_before is None
                                                      or launch_after <= launch_before - self.MIN_LAUNCH_GAIN_S)
        if job.get("cap") is None and lower and not faster_launch:
            # The current gears are outside the rules (e.g. 1st gear below the allowed speeds), so the best
            # set inside them is worse than what the car already has. Do not replace a better tune with it.
            self.opt_status.set(t("No gear set inside these rules beats the current one (Speed Metric {before:.2f}; "
                                  "the best inside the rules is {after:.2f}). Nothing was changed. Try turning off "
                                  "'Stay in recommended range' or 'Balanced', or widen the 1st gear speeds.",
                                  before=job["before"], after=after)
                                + self._launch_text(start_v, launch_before, launch_after))
            return
        for i, g in enumerate(result["gears"], start=1):
            self.vars[f"gear{i}"].set(f"{g:.3f}")
        self.vars["final"].set(f"{result['final']:.3f}")
        note = tr(" (lower, in exchange for a faster launch)") if job.get("cap") is None and lower else ""
        if job["cancel"]:
            note += tr(" (stopped early)")
        if not result.get("within_limit", True):
            note += tr(" Could not get under the Speed Metric limit with gear ratios alone (closest found).")
        if result.get("relaxed"):
            note += tr(" The recommended range could not give that 1st gear, so the full slider range was used.")
        self.opt_status.set(t("Speed Metric {before:.2f} -> {after:.2f}{note}. Not saved until you press Apply Changes.",
                              before=job["before"], after=after, note=note.rstrip("."))
                            + self._launch_text(start_v, launch_before, launch_after))

    MIN_LAUNCH_GAIN_S = 0.05    # smallest launch gain that justifies a lower Speed Metric in balanced mode

    @staticmethod
    def _launch_text(start_v, before, after) -> str:
        """' Launch 59-150 km/h: 2.45 s -> 2.20 s.' (empty when it was not calculated)."""
        if before is None or after is None:
            return ""
        return " " + t("Launch {start:g}-150 km/h: {before:.2f} s -> {after:.2f} s.",
                       start=start_v, before=before, after=after)

    def _update_performance(self) -> None:
        try:
            metric, body = self._performance_text()
        except Exception:
            metric, body = None, "  " + tr("Not available")
        self._last_metric = metric
        self._perf_var.set(body)
        self._show_metric(metric)

    def _show_metric(self, metric) -> None:
        """Speed Metric line with an up/down marker against the value saved in the game (as in the tune screen)."""
        if metric is None:
            self._metric_var.set("")
            self._marker_var.set("")
            return
        self._metric_var.set(t("Speed Metric: {value:.2f}", value=metric))
        base = getattr(self, "_perf_baseline", None)
        delta = round(metric - base, 2) if base is not None else 0.0
        if delta > 0:
            self._marker_var.set(f"\u25b2 +{delta:.2f}")
            self._marker_label.configure(text_color=("#168a45", "#4cd987"))
        elif delta < 0:
            self._marker_var.set(f"\u25bc {delta:.2f}")
            self._marker_label.configure(text_color=("#c0392b", "#ff6b5e"))
        else:
            self._marker_var.set("")

    def mark_saved(self) -> None:
        """The values on screen were just written to the save: they are the new reference for the marker."""
        self._perf_baseline = getattr(self, "_last_metric", None)
        self._show_metric(self._last_metric)

    def _compute_saved_metric(self, gears: dict):
        sm = utils.speed_metric
        info = self._perf_info
        if info is None or not sm.has_car(info["code"]) or info["swapped"]:
            return None
        try:
            r = sm.compute(info["code"], info["levels"], gears["ratios"], gears["final"])
        except Exception:
            return None
        return r["speed_metric"] if r else None

    def _set_speeds(self, values) -> None:
        """Show each gear's top speed next to its row; the fastest one is highlighted (as in the game)."""
        best = max(values) if values else None
        accent = ctk.ThemeManager.theme["CTkButton"]["fg_color"]
        normal = ctk.ThemeManager.theme["CTkLabel"]["text_color"]
        for i in range(1, self._perf_gear_count + 1):
            entry = self._speed_vars.get(f"gear{i}")
            if entry is None:
                continue
            var, label = entry
            if values is None:
                var.set("")
                continue
            var.set(f"{int(values[i - 1])} km/h")
            label.configure(text_color=accent if values[i - 1] == best else normal)

    def _performance_text(self):
        """Returns (Speed Metric or None, text of the other lines)."""
        sm = utils.speed_metric
        info = self._perf_info
        self._set_speeds(None)
        self._reverse_speed_var.set("")
        if info is None or not sm.has_car(info["code"]):
            return None, "  " + tr("Not available for this car.")
        if info["swapped"]:
            return None, "  " + tr("Not available: this car has an engine swap.")
        try:
            ratios, final = self._current_ratios()
        except ValueError:
            return None, "  " + tr("(type valid numbers in the gear fields)")
        try:
            reverse = float(self.vars["reverse"].get().replace(",", "."))
        except ValueError:
            reverse = None
        r = sm.compute(info["code"], info["levels"], ratios, final, setup=self._current_grip_setup(),
                       reverse=reverse)
        if r is None:
            return None, "  " + tr("(gear ratios must be greater than zero)")
        self._set_speeds(r["gear_speeds"])
        if r.get("reverse_speed"):
            self._reverse_speed_var.set(f"{int(r['reverse_speed'])} km/h")
        t150 = f"{r['time_0_150']:.1f} s" if r["time_0_150"] else tr("never")
        text = ("  " + t("Top speed: {v} km/h", v=int(r["top_speed"])) + "\n  "
                + t("Weight: {kg} kg   0-150: {time}", kg=int(r["mass"]), time=t150))
        if r["rolling_time"]:
            roll = "  " + t("Rolling start {start}-150: {time:.1f} s", start=int(sm.ROLLING_START_KMH),
                           time=r["rolling_time"])
            if r["rolling_time_nitro"]:
                roll += "  " + t("(nitro: {time:.1f} s, lasts {last:.0f} s)",
                                 time=r["rolling_time_nitro"], last=r["nitro_seconds"])
            text += "\n" + roll
            info = r.get("start_info") or {}
            if info:
                text += ("\n  " + t("Start: gear {gear}, {rpm:.0f} rpm", gear=info["gear"], rpm=info["rpm"])
                         + (t(", turbo {bar:.2f} bar", bar=info["boost_bar"]) if r.get("has_turbo") else ""))
            if r.get("has_turbo") and r.get("rolling_time_no_lag"):
                text += "\n  " + t("Turbo lag costs {time:.1f} s here",
                                       time=r["rolling_time"] - r["rolling_time_no_lag"])
            g = r.get("grip_info")
            if r.get("traction_limited_until"):
                suffix = tr(" (TCS off)") if (g and not g["tcs"]) else ""
                text += "\n  " + t("Traction limited until {v} km/h{suffix}",
                                    v=int(round(r["traction_limited_until"])), suffix=suffix)
            elif r.get("traction_limited_until_full_boost"):
                text += "\n  " + t("Traction limited until {v} km/h (at full boost)",
                                    v=int(round(r["traction_limited_until_full_boost"])))
            if r.get("traction_first_gear_kmh") and g:
                text += "\n  " + t("Grip min 1st gear: ~{v} km/h ({drive}, {front}/{rear}, TCS {tcs})",
                                    v=int(round(r["traction_first_gear_kmh"])), drive=g["drive_label"],
                                    front=g["front_tire_type"], rear=g["rear_tire_type"],
                                    tcs=tr("on") if g["tcs"] else tr("off"))
                if r["traction_first_gear_kmh"] > sm.AUTO_FIRST_GEAR_MAX_KMH:
                    text += "\n  " + t("(worst case; the automatic 1st gear stays at {v} km/h or less)",
                                        v=int(sm.AUTO_FIRST_GEAR_MAX_KMH))
        cap = self._metric_cap()
        if cap:
            gap = r["speed_metric"] - cap
            text += ("\n  " + (t("Limit {cap:g}: over by {gap:.2f}", cap=cap, gap=gap) if gap > 0
                              else t("Limit {cap:g}: OK ({gap:.2f} below)", cap=cap, gap=-gap)))
        for i in range(len(ratios) - 1):
            if ratios[i] < ratios[i + 1]:
                text += "\n  " + t("Warning: gear {b} is higher than gear {a}", b=i + 2, a=i + 1)
                break
        if self.ideal:
            # Pair each gear with its own band (a car can have more gears than the game's table lists a band
            # for, e.g. a 6th gear added by the transmission part) and the final gear with the final band.
            pairs = list(zip(ratios, self.ideal[0])) + [(final, self.ideal[1])]
            if any(not (lo - 1e-9 <= v <= hi + 1e-9) for v, (lo, hi) in pairs):
                text += "\n  " + tr("Some ratios are outside the game's recommended range (orange)")
        return r["speed_metric"], text + "\n  " + tr("(estimate, may differ slightly)")

    def refresh_language(self) -> None:
        """Texts that are built in code (not stored in widgets) are generated again."""
        self.sync_selector()
        if getattr(self, "loaded_id", 0) and hasattr(self, "_sym_combo"):
            self._sym_refresh_language()
        if getattr(self, "loaded_id", 0) and hasattr(self, "_perf_var"):
            self._update_performance()
            self._update_profile_status()

    # ----- Tune profiles (C1 / Wangan) -----
    def _profiles_panel(self) -> None:
        tp = utils.tune_profiles
        self._section("Tune profiles (C1 / Wangan)")
        self._prof_undo = None
        self._prof_msg = ""
        self._prof_busy = False
        self._prof_status = ctk.StringVar(value="")
        self._prof_gears = ctk.BooleanVar(value=False)
        self._row += 1
        box = ctk.CTkFrame(self, fg_color="transparent")
        box.grid(row=self._row, column=0, columnspan=2, padx=10, pady=(2, 2), sticky="w")
        prof_label = ctk.CTkLabel(box, textvariable=self._prof_status, justify="left", anchor="w",
                                  wraplength=430, font=ctk.CTkFont(size=13))
        prof_label.pack(anchor="w", pady=(0, 4))
        self._autowrap(prof_label, margin=34)
        quiet = ("gray65", "gray35")
        for name in tp.PROFILE_NAMES:
            line = ctk.CTkFrame(box, fg_color="transparent")
            line.pack(anchor="w", pady=2)
            ctk.CTkLabel(line, text=name, width=64, anchor="w",
                         font=ctk.CTkFont(weight="bold")).pack(side="left")
            ctk.CTkButton(line, text=f"Use {name}", width=96,
                          command=lambda n=name: self._profile_use(n)).pack(side="left", padx=(0, 6))
            ctk.CTkButton(line, text="Save current", width=104,
                          command=lambda n=name: self._profile_save(n)).pack(side="left", padx=(0, 6))
            ctk.CTkButton(line, text="Suggested", width=96,
                          command=lambda n=name: self._profile_suggested(n)).pack(side="left")
        tools = ctk.CTkFrame(box, fg_color="transparent")
        tools.pack(anchor="w", pady=(4, 0))
        ctk.CTkSwitch(tools, text="Include gear ratios when saving",
                      variable=self._prof_gears).pack(side="left", padx=(0, 12))
        ctk.CTkButton(tools, text="Undo", width=70, fg_color=quiet,
                      command=self._profile_undo_click).pack(side="left")
        note_label = ctk.CTkLabel(box, justify="left", anchor="w", text_color="gray", wraplength=430,
                     font=ctk.CTkFont(size=12),
                     text="Profiles are saved per car model in perfis_setup.json (next to the program). "
                          "Use fills the fields below; press Save to write it to the game. "
                          "Suggested values come from the car's physics and are not tested in the "
                          "game; toe and torque balance are left as they are. "
                          "Hover over a setting name below for an explanation of what it does.")
        note_label.pack(anchor="w", pady=(4, 0))
        self._autowrap(note_label, margin=34)

    # ----- Driving symptoms -----
    def _symptoms_panel(self) -> None:
        sy = utils.symptoms
        self._section("Driving symptoms")
        self._sym_plan = None
        self._sym_ids = list(sy.ORDER)
        self._sym_text = ctk.StringVar(value="")
        self._row += 1
        box = ctk.CTkFrame(self, fg_color="transparent")
        box.grid(row=self._row, column=0, columnspan=2, padx=10, pady=(2, 2), sticky="w")
        intro = ctk.CTkLabel(box, justify="left", anchor="w", text_color="gray", wraplength=430,
                             font=ctk.CTkFont(size=12),
                             text="Pick what the car does wrong and how strong the correction should be. "
                                  "The editor proposes small changes to the settings below (not tested in the "
                                  "game). Nothing is written to the save until you press Save.")
        intro.pack(anchor="w", pady=(0, 4))
        self._autowrap(intro, margin=34)
        pick = ctk.CTkFrame(box, fg_color="transparent")
        pick.pack(anchor="w", pady=2)
        self._sym_combo = ctk.CTkComboBox(pick, values=self._sym_titles(), width=290, state="readonly",
                                          command=lambda _v: self._symptom_changed())
        self._sym_combo.pack(side="left", padx=(0, 6))
        self._sym_strength = ctk.CTkComboBox(pick, values=self._sym_strengths(), width=120, state="readonly",
                                             command=lambda _v: self._symptom_changed())
        self._sym_strength.pack(side="left")
        self._sym_combo.set(self._sym_titles()[0])
        self._sym_strength.set(self._sym_strengths()[sy.DEFAULT_STRENGTH])
        self._sym_sel = (self._sym_ids[0], sy.DEFAULT_STRENGTH)
        buttons = ctk.CTkFrame(box, fg_color="transparent")
        buttons.pack(anchor="w", pady=(4, 2))
        ctk.CTkButton(buttons, text="Suggest changes", width=130,
                      command=self._symptom_suggest).pack(side="left", padx=(0, 6))
        ctk.CTkButton(buttons, text="Apply to the fields", width=130,
                      command=self._symptom_apply).pack(side="left", padx=(0, 6))
        ctk.CTkButton(buttons, text="Undo", width=70, fg_color=("gray65", "gray35"),
                      command=self._symptom_undo).pack(side="left")
        result = ctk.CTkLabel(box, textvariable=self._sym_text, justify="left", anchor="w",
                              wraplength=430, font=ctk.CTkFont(size=13))
        result.pack(anchor="w", pady=(4, 0))
        self._autowrap(result, margin=34)

    @staticmethod
    def _sym_titles():
        return [tr(utils.symptoms.SYMPTOMS[k]["title"]) for k in utils.symptoms.ORDER]

    @staticmethod
    def _sym_strengths():
        return [tr(s) for s in utils.symptoms.STRENGTHS]

    def _sym_selection(self):
        return self._sym_sel

    def _symptom_changed(self) -> None:
        # Remember the choice by id, so it survives a language change
        try:
            symptom = self._sym_ids[self._sym_titles().index(self._sym_combo.get())]
            strength = self._sym_strengths().index(self._sym_strength.get())
            self._sym_sel = (symptom, strength)
        except ValueError:
            pass
        self._sym_plan = None
        self._sym_text.set("")

    def _symptom_suggest(self) -> None:
        settings = self._form_settings()
        if settings is None:
            self._sym_plan = None
            self._sym_text.set(tr("Type valid numbers in the setting fields first."))
            return
        symptom, strength = self._sym_selection()
        info = getattr(self, "_perf_info", None)
        drive = utils.speed_metric.drive_label(info["code"], info["levels"]) if info else None
        self._sym_plan = (symptom, utils.symptoms.suggest(symptom, settings, strength, drive))
        self._sym_render()

    def _sym_render(self) -> None:
        if not self._sym_plan:
            return
        cs = utils.car_setup
        symptom, plan = self._sym_plan
        labels = {key: label for _, key, label in cs.SETTING_FIELDS}
        if not plan["changes"]:
            text = tr("Nothing to change: the values are already at the limit for this symptom, "
                      "or this car has no setting that helps.")
        else:
            lines = []
            for key, old, new, reason in plan["changes"]:
                if key in cs.LSD_TYPE_KEYS:
                    old, new = cs.lsd_type_label(old), cs.lsd_type_label(new)
                elif key in cs.DISPLAY_SCALE:                       # show what the game's menu shows
                    old, new = _plain_number(old / cs.DISPLAY_SCALE[key]), _plain_number(new / cs.DISPLAY_SCALE[key])
                lines.append(f"• {tr(labels.get(key, key))}: {old} -> {new}\n    {tr(reason)}")
            text = "\n".join(lines)
        if plan["note"]:
            text += "\n" + tr(plan["note"])
        self._sym_text.set(text)

    def _symptom_apply(self) -> None:
        if not self._sym_plan:
            self._sym_text.set(tr("Press 'Suggest changes' first."))
            return
        _, plan = self._sym_plan
        if not plan["changes"]:
            self._sym_render()
            return
        self._remember_for_undo()
        self._fill_settings({key: new for key, _old, new, _r in plan["changes"]})
        count = len(plan["changes"])
        self._sym_plan = None
        self._sym_text.set(t("{count} setting(s) changed in the fields. Press Save to write them to the game, "
                             "or Undo to go back.", count=count))
        self._update_profile_status()

    def _symptom_undo(self) -> None:
        self._profile_undo_click()
        self._sym_plan = None
        self._sym_text.set(self._prof_msg)

    def _sym_refresh_language(self) -> None:
        index = self._sym_ids.index(self._sym_selection()[0])
        strength = self._sym_selection()[1]
        self._sym_combo.configure(values=self._sym_titles())
        self._sym_strength.configure(values=self._sym_strengths())
        self._sym_combo.set(self._sym_titles()[index])
        self._sym_strength.set(self._sym_strengths()[strength])
        self._sym_render()

    def _profile_code(self):
        info = getattr(self, "_perf_info", None)
        return info["code"] if info else None

    def _form_settings(self):
        """Numeric setting values from the form, or None when one is not a number."""
        cs = utils.car_setup
        out = {}
        try:
            for key in getattr(self, "setting_keys", []):
                raw = self.vars[f"set_{key}"].get()
                out[key] = (cs.lsd_type_value(raw) if key in cs.LSD_TYPE_KEYS
                            else float(str(raw).strip().replace(",", ".")))
        except (KeyError, ValueError):
            return None
        return out

    def _form_gears(self):
        try:
            ratios, final = self._current_ratios()
        except (ValueError, KeyError):
            return None
        return {"ratios": ratios, "final": final}

    @staticmethod
    def _plain(value) -> str:
        f = float(value)
        return str(int(f)) if f.is_integer() else str(f)

    def _fill_settings(self, settings: dict) -> None:
        cs = utils.car_setup
        self._prof_busy = True
        try:
            for key, value in settings.items():
                name = f"set_{key}"
                if key not in getattr(self, "setting_keys", []) or name not in self.vars:
                    continue
                self.vars[name].set(cs.lsd_type_label(int(value)) if key in cs.LSD_TYPE_KEYS
                                    else self._plain(value))
        finally:
            self._prof_busy = False

    def _fill_gears(self, gears: dict) -> bool:
        count = len([n for n in self.vars if n.startswith("gear") and n[4:].isdigit()])
        if len(gears["ratios"]) != count:
            return False
        self._prof_busy = True
        try:
            for i, r in enumerate(gears["ratios"], start=1):
                self.vars[f"gear{i}"].set(self._plain(r) if float(r).is_integer() else str(r))
            self.vars["final"].set(str(gears["final"]))
        finally:
            self._prof_busy = False
        return True

    def _remember_for_undo(self) -> None:
        self._prof_undo = (self._form_settings(), self._form_gears())

    def _profile_message(self, text: str) -> None:
        self._prof_msg = text
        self._update_profile_status()

    def _profile_save(self, name: str) -> None:
        tp = utils.tune_profiles
        code = self._profile_code()
        settings = self._form_settings()
        if code is None or not settings:
            self._profile_message(tr("Cannot save: this car is not recognized or a value is not a number."))
            return
        gears = None
        if self._prof_gears.get():
            gears = self._form_gears()
            if gears is None:
                self._profile_message(tr("Cannot save: type valid numbers in the gear fields first."))
                return
        if name in tp.get(code) and not messagebox.askyesno(
                "Tune profiles", t("Replace the saved {name} profile of {code}?", name=name, code=code)):
            return
        try:
            tp.save_profile(code, name, settings, gears)
        except OSError as err:
            messagebox.showerror("Tune profiles", t("Could not write {path}\n\n{err}", path=tp.store_path(), err=err))
            return
        self._profile_message(t("Saved the current values as {name}{extra}.", name=name,
                                extra=tr(" (with gear ratios)") if gears else ""))

    def _profile_use(self, name: str) -> None:
        tp = utils.tune_profiles
        code = self._profile_code()
        profile = tp.get(code).get(name) if code else None
        if profile is None:
            self._profile_message(t("No {name} profile saved for this car yet. Set the car up and press "
                                    "'Save current', or try 'Suggested'.", name=name))
            return
        self._remember_for_undo()
        self._fill_settings(profile["settings"])
        note = ""
        if profile.get("gears") and not self._fill_gears(profile["gears"]):
            note = tr(" Gear ratios were not loaded (different number of gears).")
        self._profile_message(t("{name} loaded.{note} Press Save to write it to the game.", name=name, note=note))

    def _profile_suggested(self, name: str) -> None:
        tp = utils.tune_profiles
        code = self._profile_code()
        preset = tp.suggested(code, name) if code else None
        if not preset:
            self._profile_message(tr("There are no suggested values for this car."))
            return
        self._remember_for_undo()
        self._fill_settings(preset)
        self._profile_message(t("Suggested {name} values loaded (not tested in the game). "
                                "Use 'Save current' to keep them as your profile, or Save to write them.", name=name))

    def _profile_undo_click(self) -> None:
        if not self._prof_undo:
            self._profile_message(tr("Nothing to undo."))
            return
        settings, gears = self._prof_undo
        self._prof_undo = None
        if settings:
            self._fill_settings(settings)
        if gears:
            self._fill_gears(gears)
        self._profile_message(tr("Previous values restored."))

    def _on_form_change(self) -> None:
        if getattr(self, "_prof_busy", False):
            return
        self._prof_msg = ""
        if getattr(self, "_sym_plan", None):
            self._sym_plan = None
            self._sym_text.set("")
        self._update_profile_status()

    def _update_profile_status(self) -> None:
        try:
            tp = utils.tune_profiles
            code = self._profile_code()
            if code is None:
                state = tr("This car is not recognized, so profiles are not available.")
            else:
                saved = tp.get(code)
                settings = self._form_settings() or {}
                gears = self._form_gears()
                same = [n for n in tp.PROFILE_NAMES if n in saved and tp.matches(saved[n], settings, gears)]
                have = ", ".join(n for n in tp.PROFILE_NAMES if n in saved) or tr("none yet")
                state = (t("{code}: saved profiles: {have}. ", code=code, have=have)
                         + (t("Current values = {names}.", names=tr(" and ").join(same)) if same
                            else tr("Current values do not match a saved profile.")))
            self._prof_status.set((self._prof_msg + "\n" if self._prof_msg else "") + state)
        except Exception:
            self._prof_status.set("")

    # ----- Load / collect -----
    def load(self) -> None:
        id = self.vehicle_list.get_last_selected_id()
        setup = utils.io.get_car_setup(id) if id != 0 else None
        if setup is None:
            self.show_message("Select a car in 'Vehicles List' first.")
            return

        self.clean_widget()
        self.loaded_id = id
        self._row = -1
        cs = utils.car_setup
        self.sync_selector()

        self._perf_info = utils.io.get_car_tuning(id)
        self._profiles_panel()
        self._symptoms_panel()
        self._section("Gearing")
        gears = setup["gears"]
        self._row += 1
        ctk.CTkLabel(self, text=T("Number of gears: {count} (cannot be changed)", count=gears["count"])).grid(
            row=self._row, column=0, columnspan=2, padx=10, pady=3, sticky="w")
        sm = utils.speed_metric
        known = self._perf_info is not None and sm.has_car(self._perf_info["code"])
        ideal = sm.ideal_ranges(self._perf_info["code"]) if known else None
        self._perf_baseline = self._compute_saved_metric(gears)
        self._last_metric = None
        self._speed_vars = {}
        self.ideal = ideal
        for i, ratio in enumerate(gears["ratios"], start=1):
            band = ideal[0][i - 1] if ideal and i <= len(ideal[0]) else None
            self._ratio_row(f"gear{i}", T("Gear {n}", n=i), ratio, *sm.GEAR_LIMITS, band=band, speed=True)
        self._ratio_row("final", "Final gear", gears["final"], *sm.FINAL_LIMITS,
                        band=ideal[1] if ideal else None)
        self._reverse_row(gears["reverse"])
        self._performance_panel(len(gears["ratios"]))

        self.setting_keys = []
        shown = None
        for section, key, label in cs.SETTING_FIELDS:
            if key not in setup["settings"]:
                continue
            if section != shown:
                self._section(section)
                shown = section
            if key in cs.LSD_TYPE_KEYS:
                self._option(f"set_{key}", label, cs.LSD_TYPE_LABELS,
                             cs.lsd_type_label(setup["settings"][key]), width=120)
            elif key in cs.ON_OFF_SETTINGS:
                self._menu(f"set_{key}", label, ("OFF", "ON"), setup["settings"][key], kind="onoff", width=120)
            elif key in cs.MENU_CHOICES:
                lo, hi = cs.MENU_CHOICES[key]
                self._menu(f"set_{key}", label, range(lo, hi + 1), setup["settings"][key],
                           scale=cs.DISPLAY_SCALE.get(key, 1), width=120)
            else:
                self._entry(f"set_{key}", label, setup["settings"][key])
            self.setting_keys.append(key)

        self._section("Tires")
        tires = setup["tires"]
        code = self._profile_code()
        self._rotor_menus = {}
        for side in ("front", "rear"):
            self._option(f"tire_{side}_type", T(f"{side.title()} tire compound"),
                         cs.TIRE_TYPES, tires[f"{side}_type"], width=120)
            lim = utils.tire_limits.get(code, side)
            if lim:
                self._tire_size_rows(side, lim, tires[side])
            else:                                     # car without size data: free typing as before
                for key, label in cs.TIRE_FIELDS:
                    self._entry(f"tire_{side}_{key}", T(f"{side.title()} {label.lower()}"), tires[side][key])

        self._section("Brake discs")
        for side in ("front", "rear"):
            lim = utils.tire_limits.get(code, side)
            for key, label in cs.BRAKE_FIELDS:
                name, text = f"brake_{side}_{key}", T(f"{side.title()} {label.lower()}")
                if key == "RotorScale_0" and lim:
                    current = int(setup["brakes"][side][key])
                    inch = int(tires[side]["Inchi_0"])
                    combo = self._option(name, text, utils.tire_limits.rotor_options(lim, inch, current),
                                         current, width=120)
                    self._rotor_menus[side] = (lim, combo, self.vars[name])
                else:
                    self._entry(name, text, setup["brakes"][side][key])

        for name in ("set_TCS", "set_TorqueBalane", "tire_front_type", "tire_rear_type"):
            if name in self.vars:
                self.vars[name].trace_add("write", lambda *_: self._update_performance())
        self._update_performance()
        for name, var in self.vars.items():
            if name.startswith("set_") or (name.startswith("gear") and name[4:].isdigit()) or name == "final":
                var.trace_add("write", lambda *_: self._on_form_change())
        self._update_profile_status()

        self._section("Paint")
        paint = setup["paint"]
        self._switch("genuine", "Use factory color (turn off to use the custom colors below)", paint["genuine"])
        self._entry("main_index", "Factory body color index", paint["main_index"])
        self._entry("sub_index", "Factory sub color index (-1 = none)", paint["sub_index"])
        for slot, title in (("main", "Custom main color"), ("sub", "Custom sub color")):
            self._switch(f"{slot}_enabled", T(f"{title}: enabled"), paint[slot]["enabled"])
            self._color(f"{slot}_color", T(title), paint[slot]["color"])
            self._entry(f"{slot}_metal", T(f"{title}: metallic (0-1)"), paint[slot]["metal"])
            self._entry(f"{slot}_matte", T(f"{title}: matte (0-1)"), paint[slot]["matte"])

        self._section("License plate")
        plate = setup["plate"]
        self._option("plate_area", "Area", cs.PLATE_AREAS, plate["area"], width=200)
        for key, label in cs.PLATE_NUMBERS:
            if key == "IndividualNumberHyphen_0":
                self._menu(f"plate_{key}", label, ("OFF", "ON"), plate[key], kind="onoff", width=120)
            else:
                self._entry(f"plate_{key}", label, plate[key])

        self._row += 1
        ctk.CTkLabel(self, justify="left", text_color="gray",
                     text="The game's own limits for these values are not checked here.\n"
                          "Keep values close to what the game menus allow.\n"
                          "Use Apply (or Save) to write the changes.").grid(
            row=self._row, column=0, columnspan=2, padx=10, pady=(14, 6), sticky="w")

    def collect(self) -> dict | None:
        """Current form values (text as typed), or None if no car is loaded."""
        if not self.loaded_id or not self.vars:
            return None
        v = {name: var.get() for name, var in self.vars.items()}
        cs = utils.car_setup
        count = len([n for n in v if n.startswith("gear") and n[4:].isdigit()])
        paint = {"genuine": v["genuine"], "main_index": v["main_index"], "sub_index": v["sub_index"]}
        for slot in ("main", "sub"):
            paint[slot] = {"enabled": v[f"{slot}_enabled"], "color": v[f"{slot}_color"],
                           "metal": v[f"{slot}_metal"], "matte": v[f"{slot}_matte"]}
        return {
            "settings": {key: (cs.lsd_type_value(v[f"set_{key}"]) if key in cs.LSD_TYPE_KEYS
                               else v[f"set_{key}"]) for key in self.setting_keys},
            "gears": {"ratios": [v[f"gear{i}"] for i in range(1, count + 1)],
                      "final": v["final"], "reverse": v["reverse"]},
            "plate": {"area": v["plate_area"], **{k: v[f"plate_{k}"] for k, _ in cs.PLATE_NUMBERS}},
            "paint": paint,
            "tires": {
                "front_type": v["tire_front_type"], "rear_type": v["tire_rear_type"],
                **{side: {k: v[f"tire_{side}_{k}"] for k, _ in cs.TIRE_FIELDS} for side in ("front", "rear")},
            },
            "brakes": {side: {k: v[f"brake_{side}_{k}"] for k, _ in cs.BRAKE_FIELDS}
                       for side in ("front", "rear")},
        }

class status_section(ctk.CTkFrame):
    def __init__(self, master, **kwargs) -> None:
        super().__init__(master, **kwargs)

    # For deconstruct placeholder label and previous entries
    def update_player_data(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

    # We get the data and prepare to display it on the UI element
    def get_player_data(self) -> None:
        FLAG = utils.io.PLAYER_DATA_FLAG.R
        self.update_player_data()
        
        # Get JSON data from Backend
        player_data = utils.io.get_player_data(FLAG)

        self.stats_title = ctk.CTkLabel(self, text="Player Stats", fg_color="transparent",
                                        anchor="center", font=ctk.CTkFont(size=16, weight="bold"))
        self.stats_title.grid(row=0, column=0, columnspan=2, padx=20, pady=(0, 10), sticky="ew")
        self.grid_columnconfigure(1, weight=1)

        for i, value in enumerate(utils.constants.STATUS_STRINGS, start=0):
            stats = ctk.CTkLabel(self, text=value, fg_color="transparent", width=120, anchor="w")
            stats.grid(row=(i+1), column=0, padx=10, sticky="w")
            
            # If conditional for formatting purposes
            if i in {0, 1, 2}:
                stats_value = ctk.CTkLabel(self, text=f"{player_data[i]:,}",
                                           fg_color="transparent")
            elif (i == 8):
                stats_value = ctk.CTkLabel(self, text=f"{player_data[i]:,} km",
                                           fg_color="transparent")
            elif (i == 11):
                stats_value = ctk.CTkLabel(self, text=f"{len(self.vehicle_list.buttons)}",
                                           fg_color="transparent")
            else:
                stats_value = ctk.CTkLabel(self, text=player_data[i],
                                           fg_color="transparent")

            stats_value.grid(row=(i+1), column=1, padx=10, sticky="w")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Set window attributes
        self.title(tr("Tokyo Xtreme Racer - Save Editor"))
        self.iconbitmap('./app.ico')
        self.geometry(f"{1030}x{760}")

        # Bootstrap things
        utils.io.check_tmp_exist()
        utils.io.set_default_start_dir()
        utils.io.set_default_backup_dir()

        # Adjust rows and columns
        self.grid_columnconfigure(1, weight=0)
        self.grid_columnconfigure(2, weight=0)
        self.grid_columnconfigure(3, weight=1)

        # create TabView
        self.tab_view = ctk.CTkTabview(self, command=self.on_tab_change, width=500)
        self.tab_view.grid(row=0, rowspan=4, column=1, padx=10,
                           pady=(5,10), sticky="nsew")
        
        # Add player status section
        self.player_stats = status_section(self, width=200)
        self.player_stats.grid(row=0, rowspan=4, column=3, padx=(0, 10),
                               pady=(10, 10),sticky="nsew")

        # Draggable divider between the middle column and the player stats
        self.sash = ctk.CTkFrame(self, width=8, fg_color=("gray70", "gray30"), corner_radius=4,
                                 cursor="sb_h_double_arrow")
        self.sash.grid(row=0, rowspan=4, column=2, pady=(10, 10), sticky="ns")
        self.sash.bind("<B1-Motion>", self.drag_sash)
        self.grid_rowconfigure(3, weight=1)

        # Control frame
        self.control_frame = control_section(self, width=160)
        self.control_frame.grid(row=0, rowspan=4, column=0, sticky="ns")

        # Prepares tab
        # Player data tab
        self.player_data_tab = self.tab_view.add("Player Data")
        self.player_data = player_data_tab(self.player_data_tab)

        # Vehicles list tab
        self.vehicle_list_tab = self.tab_view.add("Vehicles List")
        self.vehicle_list = vehicle_list_tab(self.vehicle_list_tab)

        # Vehicles upgrade
        self.vehicle_upgrades_tab = self.tab_view.add("Vehicle Upgrades")
        self.vehicle_upgrades = vehicle_upgrade_tab(self.vehicle_upgrades_tab)

        # Vehicle setup (plate, paint, suspension, gearing, tires, brakes)
        self.vehicle_setup_tab = self.tab_view.add("Vehicle Setup")
        self.vehicle_setup = vehicle_setup_tab(self.vehicle_setup_tab)

        self.translate_tabs()

        # We set controllers & keybinds here
        self.set_controller()
        self.set_keybind()

    def translate_tabs(self) -> None:
        """Tab names stay in English inside the code; only the text on the tab buttons is translated."""
        for name, button in self.tab_view._segmented_button._buttons_dict.items():
            button.configure(text=tr(name))

    def refresh_language(self) -> None:
        self.title(tr("Tokyo Xtreme Racer - Save Editor"))
        utils.i18n.retranslate(self)
        self.translate_tabs()
        self.vehicle_setup.refresh_language()

    def drag_sash(self, event) -> None:
        # Width of the middle column = mouse x relative to its left edge
        width = event.x_root - self.tab_view.winfo_rootx()
        limit = self.winfo_width() - (self.tab_view.winfo_x() + 8 + 150)
        self.tab_view.configure(width=int(max(300, min(width, limit))))

    def set_controller(self):
        # Tabs
        self.player_data.control_frame = self.control_frame
        self.vehicle_list.control_frame = self.control_frame
        self.vehicle_upgrades.control_frame = self.control_frame
        self.vehicle_setup.control_frame = self.control_frame

        self.player_stats.control_frame = self.control_frame
        self.player_stats.vehicle_list = self.vehicle_list

        # Tab with Tab
        self.vehicle_list.vehicle_upgrades = self.vehicle_upgrades
        self.vehicle_upgrades.vehicle_list = self.vehicle_list
        self.vehicle_list.vehicle_setup = self.vehicle_setup
        self.vehicle_setup.vehicle_list = self.vehicle_list
        
        # Reference for control_frame
        self.control_frame.player_data = self.player_data
        self.control_frame.vehicle_list = self.vehicle_list
        self.control_frame.vehicle_upgrades = self.vehicle_upgrades
        self.control_frame.vehicle_setup = self.vehicle_setup
        self.control_frame.tab_view = self.tab_view

        self.control_frame.player_stats = self.player_stats

    def set_keybind(self):
        # We set both the lower and upper case in case capslock on or off
        # CTRL + S; for Save
        self.bind('<Control-s>', self.control_frame.button_save_callback)
        self.bind('<Control-S>', self.control_frame.button_save_callback)

        # CTRL + SHIFT + S; for Save As
        self.bind('<Control-Shift-s>', self.control_frame.button_saveas_callback)
        self.bind('<Control-Shift-S>', self.control_frame.button_saveas_callback)

        # CTRL + O; for Open
        self.bind('<Control-o>', self.control_frame.button_open_callback)
        self.bind('<Control-O>', self.control_frame.button_open_callback)

    def on_tab_change(self):
        current_tab = self.tab_view.get()
        if current_tab == "Vehicles List":
            self.control_frame.hide_preset_io()
            self.control_frame.show_car_rm_add()
        if current_tab == "Vehicle Upgrades":
            self.control_frame.hide_car_rm_add()
            self.control_frame.show_preset_io()
        if current_tab == "Vehicle Setup":
            self.control_frame.hide_car_rm_add()
            self.control_frame.hide_preset_io()
        if current_tab == "Player Data":
            self.control_frame.hide_car_rm_add()
            self.control_frame.hide_preset_io()

app = App()
app.mainloop()