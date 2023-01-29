#======================================================================================
# PolyDAQ_1.6.py Glen's Attempt, drawn heavily from John's work (plagiarized freely)
#
#======================================================================================

import os
import sys
import time
import glob
import threading

import PyQt4.QtCore
import PyQt4.QtGui
import PyQt4.Qwt5

import functools
import PolyDAQ_Plotter                       
import PolyDAQ_A2D_thread

softwareName = 'PolyDAQ Super DUPER Awesome Beta Version 1.6.2.. March 6, 2015'
configFileName = '/home/pi/Desktop/PolyDAQ_config.txt'


#--------------------------------------------------------------------------------------
# This function scans for serial ports and returns a list of the ports found.  On a
# Linux system, it looks for USB serial ports named /dev/ttyUSB* and Bluetooth serial  
# ports named /dev/rfcomm*. 

def scan_for_serial_ports ():

    ports_found = ['Choose Port'] + glob.glob ('/dev/ttyUSB*') \
                  + glob.glob ('/dev/rfcomm*')
    return (ports_found)


# CREATE GUI ==========================================================================

class Window(PyQt4.QtGui.QMainWindow): 
    def __init__(self, parent=None):
        super(Window, self).__init__(parent)
               
        self.main_widget = PyQt4.QtGui.QWidget(self)
 
        # --------------------------------------------------------------------------------
        # Configure Hardware/Software/Some Initial Settings
        # This calls the first function, which imports settings from PolyDAQ_config.txt
        # and sets other initial values and constants:
        
        self.Configure()

        # --------------------------------------------------------------------------------

        # Construct Menu Bar
        # This is the menu bar at the top of the window.

        menu = self.menuBar()

        fileMenu = menu.addMenu ('&File')       # add a menu called 'File'
                                                # with submenus 'Change Date Filename' and 'Exit'
        
        exitAction = PyQt4.QtGui.QAction(PyQt4.QtGui.QIcon('exit.png'), '&Exit', self)        
        exitAction.setShortcut('Ctrl+Q')
        exitAction.setStatusTip('Exit application')
        exitAction.triggered.connect(self.closeEvent)
        fileMenu_exit = fileMenu.addAction(exitAction)

                                                
        fileMenu_changeDataFile = fileMenu.addAction('Change Data Filename')
        fileMenu_changeDataFile.triggered.connect (self.change_file_name)
#        
#       
#        hardwareMenu = menu.addMenu('Hardware') # add a menu named 'Hardware'
#                                                # with submenus 'Auto-Balance Bridge'
#                                                # and 'Calibrate A/D Board'
#                                                # NOT IMPLEMENTED YET.
#
#
#        balanceBridge = hardwareMenu.addAction('Auto-Balance Strain Bridge')
#        balanceBridge.triggered.connect(self.balance_bridges)
#        calibrate = hardwareMenu.addAction('Calibrate A/D Board')
#        calibrate.triggered.connect(self.calibrateBoard)
       
        helpMenu = menu.addMenu('Help')         # add menu called 'Help'
                                                # with submenus 'Plot Navigation Guide'
                                                # and 'About'
        nav = helpMenu.addAction('Plot Navigation Guide')
        nav.triggered.connect(self.plotNavigation)

        about = helpMenu.addAction('About')
        about.triggered.connect(self.aboutScreen)

        # --------------------------------------------------------------------------------

        # Create the initial plot panes and readouts

                
        self.readoutBoxWidth = 90
        self.readoutBoxHeight = 18
            

        if self.Num_TC_Chans > 0:  # If there are any Thermocouple channels...

            self.scope_display1 = PolyDAQ_Plotter.Plot( self.TC_Chan_abbrevNames,
                                                 self.time_min, self.time_max, self.TC_timeAxisName,
                                                 self.TC_min, self.TC_max, self.TC_Axis_Name)

            # I'll go ahead and define 4 data readouts; if I need them,
            # I'll attach them later
             
            self.T1_readout = PyQt4.QtGui.QLabel()
            self.T1_readout.setFixedWidth(self.readoutBoxWidth)
            self.T1_readout.setFixedHeight(self.readoutBoxHeight)
            self.T1_readout.setFrameStyle(PyQt4.QtGui.QFrame.StyledPanel)
            self.T1_readout.setAlignment(PyQt4.QtCore.Qt.AlignRight)

            self.T2_readout = PyQt4.QtGui.QLabel()
            self.T2_readout.setFixedWidth(self.readoutBoxWidth)
            self.T2_readout.setFixedHeight(self.readoutBoxHeight)
            self.T2_readout.setFrameStyle(PyQt4.QtGui.QFrame.StyledPanel)
            self.T2_readout.setAlignment(PyQt4.QtCore.Qt.AlignRight)
             
            self.T3_readout = PyQt4.QtGui.QLabel()
            self.T3_readout.setFixedWidth(self.readoutBoxWidth)
            self.T3_readout.setFixedHeight(self.readoutBoxHeight)
            self.T3_readout.setFrameStyle(PyQt4.QtGui.QFrame.StyledPanel)
            self.T3_readout.setAlignment(PyQt4.QtCore.Qt.AlignRight)

            self.T4_readout = PyQt4.QtGui.QLabel()
            self.T4_readout.setFixedWidth(self.readoutBoxWidth)
            self.T4_readout.setFixedHeight(self.readoutBoxHeight)
            self.T4_readout.setFrameStyle(PyQt4.QtGui.QFrame.StyledPanel)
            self.T4_readout.setAlignment(PyQt4.QtCore.Qt.AlignRight) 

        if self.Num_Volt_Chans > 0:  # If there are any Voltage channels...

            self.scope_display2 = PolyDAQ_Plotter.Plot( self.Volt_Chan_abbrevNames,
                                                 self.time_min, self.time_max, self.Volt_timeAxisName,
                                                 self.V_min, self.V_max, self.Volt_Axis_Name)
                                             
            # define four readouts and attach as many as needed later.
            self.V1_readout = PyQt4.QtGui.QLabel()
            self.V1_readout.setFixedWidth(self.readoutBoxWidth)
            self.V1_readout.setFixedHeight(self.readoutBoxHeight)
            self.V1_readout.setFrameStyle(PyQt4.QtGui.QFrame.StyledPanel)
            self.V1_readout.setAlignment(PyQt4.QtCore.Qt.AlignRight)
               
            self.V2_readout = PyQt4.QtGui.QLabel()
            self.V2_readout.setFixedWidth(self.readoutBoxWidth)
            self.V2_readout.setFixedHeight(self.readoutBoxHeight)
            self.V2_readout.setFrameStyle(PyQt4.QtGui.QFrame.StyledPanel)
            self.V2_readout.setAlignment(PyQt4.QtCore.Qt.AlignRight)

            self.V3_readout = PyQt4.QtGui.QLabel()
            self.V3_readout.setFixedWidth(self.readoutBoxWidth)
            self.V3_readout.setFixedHeight(self.readoutBoxHeight)
            self.V3_readout.setFrameStyle(PyQt4.QtGui.QFrame.StyledPanel)
            self.V3_readout.setAlignment(PyQt4.QtCore.Qt.AlignRight)

            self.V4_readout = PyQt4.QtGui.QLabel()
            self.V4_readout.setFixedWidth(self.readoutBoxWidth)
            self.V4_readout.setFixedHeight(self.readoutBoxHeight)
            self.V4_readout.setFrameStyle(PyQt4.QtGui.QFrame.StyledPanel)
            self.V4_readout.setAlignment(PyQt4.QtCore.Qt.AlignRight)


        if self.Num_Strain_Chans > 0:  # If there are any Strain channels...

            self.scope_display3 = PolyDAQ_Plotter.Plot(self.Strain_Chan_abbrevNames,
                                                 self.time_min, self.time_max, self.Srain_timeAxisName,
                                                 self.S_min, self.S_max, self.Strain_Axis_Name)      

            # define four readouts and attach as many as needed later.
            self.S1_readout = PyQt4.QtGui.QLabel()
            self.S1_readout.setFixedWidth(self.readoutBoxWidth)
            self.S1_readout.setFixedHeight(self.readoutBoxHeight)
            self.S1_readout.setFrameStyle(PyQt4.QtGui.QFrame.StyledPanel)
            self.S1_readout.setAlignment(PyQt4.QtCore.Qt.AlignRight)

            self.S2_readout = PyQt4.QtGui.QLabel()
            self.S2_readout.setFixedWidth(self.readoutBoxWidth)
            self.S2_readout.setFixedHeight(self.readoutBoxHeight)
            self.S2_readout.setFrameStyle(PyQt4.QtGui.QFrame.StyledPanel)
            self.S2_readout.setAlignment(PyQt4.QtCore.Qt.AlignRight)

            self.S3_readout = PyQt4.QtGui.QLabel()
            self.S3_readout.setFixedWidth(self.readoutBoxWidth)
            self.S3_readout.setFixedHeight(self.readoutBoxHeight)
            self.S3_readout.setFrameStyle(PyQt4.QtGui.QFrame.StyledPanel)
            self.S3_readout.setAlignment(PyQt4.QtCore.Qt.AlignRight)

            self.S4_readout = PyQt4.QtGui.QLabel()
            self.S4_readout.setFixedWidth(self.readoutBoxWidth)
            self.S4_readout.setFixedHeight(self.readoutBoxHeight)
            self.S4_readout.setFrameStyle(PyQt4.QtGui.QFrame.StyledPanel)
            self.S4_readout.setAlignment(PyQt4.QtCore.Qt.AlignRight)


        # Set up Splitter Frames--------------------------------------------------------

        mainBox = PyQt4.QtGui.QVBoxLayout()
        
        # LEFT COLUMN of Groups (Left side of splitter)

        left_supergroup = PyQt4.QtGui.QFrame()  
        
        left_vbox = PyQt4.QtGui.QVBoxLayout()       

        # add plots and other widgets to left column
        left_vbox.addWidget(self.createInitialSettingsGroup()) 
        left_vbox.addWidget(self.createChooseSignalsGroup())
        left_vbox.addWidget(self.createChooseTimeGroup())
        left_vbox.addWidget(self.createStartStopGroup())
        
        # Set up the statusBox status box... that we created earlier

        self.statusBox = PyQt4.QtGui.QTextEdit()
        self.statusBox.append(self.initText)   # this text is generated by the configure module 
        self.statusBox.append('STATUS: Not connected. \nClick CHOOSE PORT to begin.\n')
        self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
        self.statusBox.setReadOnly(True)
        self.statusBox.setLineWrapMode(1)   #wrap to widget width
        left_vbox.addWidget(self.statusBox)
        
        left_supergroup.setLayout(left_vbox)

        splitter_horiz = PyQt4.QtGui.QSplitter(PyQt4.QtCore.Qt.Horizontal)

        splitter_horiz.addWidget(left_supergroup)
        
        splitter_vert = PyQt4.QtGui.QSplitter(PyQt4.QtCore.Qt.Vertical)


        # THERMOCOUPLE PLOT GROUP (top right splitter frame)

        if self.Num_TC_Chans >0:

            plot1_group = PyQt4.QtGui.QFrame()
            plot1_group_layout = PyQt4.QtGui.QGridLayout()

            # add graph
            plot1_group_layout.addWidget(self.scope_display1,                            0, 0, 9, 6)

            # now add up to 4 readouts
            if self.Num_TC_Chans >=1:   plot1_group_layout.addWidget(self.T1_readout,    0, 6)
            if self.Num_TC_Chans >=2:   plot1_group_layout.addWidget(self.T2_readout,    1, 6)
            if self.Num_TC_Chans >=3:   plot1_group_layout.addWidget(self.T3_readout,    2, 6)
            if self.Num_TC_Chans >=4:   plot1_group_layout.addWidget(self.T4_readout,    3, 6)
        
            plot1_group_layout.setColumnStretch(0, 1)
            plot1_group_layout.setColumnStretch(1, 0)        

            plot1_group.setLayout(plot1_group_layout)

            splitter_vert.addWidget(plot1_group)


        # VOLTAGE PLOT GROUP (middle right splitter frame)

        if self.Num_Volt_Chans >0:

            plot2_group = PyQt4.QtGui.QFrame()
            plot2_group_layout = PyQt4.QtGui.QGridLayout()

            # add graph
            plot2_group_layout.addWidget(self.scope_display2,                           0, 0, 9, 6)

            # now add up to 4 readouts
            if self.Num_Volt_Chans >=1:   plot2_group_layout.addWidget(self.V1_readout, 0, 6, 1, 1)
            if self.Num_Volt_Chans >=2:   plot2_group_layout.addWidget(self.V2_readout, 1, 6)
            if self.Num_Volt_Chans >=3:   plot2_group_layout.addWidget(self.V3_readout, 2, 6)
            if self.Num_Volt_Chans >=4:   plot2_group_layout.addWidget(self.V4_readout, 3, 6)

            plot2_group_layout.setColumnStretch(0, 1)
            plot2_group_layout.setColumnStretch(1, 0)
        
            plot2_group.setLayout(plot2_group_layout)

            splitter_vert.addWidget(plot2_group)


        # STRAIN GAGE PLOT GROUP (middle right splitter frame)

        if self.Num_Strain_Chans >0:

            plot3_group = PyQt4.QtGui.QFrame()
            plot3_group_layout = PyQt4.QtGui.QGridLayout()

            # add graph
            plot3_group_layout.addWidget(self.scope_display3,      0, 0, 9, 6)

            # now add up to 4 readouts
            if self.Num_Strain_Chans >=1:   plot3_group_layout.addWidget(self.S1_readout, 0, 6, 1, 1)
            if self.Num_Strain_Chans >=2:   plot3_group_layout.addWidget(self.S2_readout, 1, 6)
            if self.Num_Strain_Chans >=3:   plot3_group_layout.addWidget(self.S3_readout, 2, 6)
            if self.Num_Strain_Chans >=4:   plot3_group_layout.addWidget(self.S4_readout, 3, 6)

            plot3_group_layout.setColumnStretch(0, 1)
            plot3_group_layout.setColumnStretch(1, 0)
        
            plot3_group.setLayout(plot3_group_layout)

            splitter_vert.addWidget(plot3_group)


        splitter_horiz.addWidget(splitter_vert)
        splitter_horiz.setStretchFactor(0,0)
        splitter_horiz.setStretchFactor(1,1)
        
#        splitter_horiz.setSizes([200, 1000])

        # There's some kind of timer that's needed...oh, there's one on that shelf
        self.update_timer = PyQt4.QtCore.QTimer ()
        
        # Complete look of window: title, icon, size, location
        self.setWindowIcon(PyQt4.QtGui.QIcon('polydaq_icon.png'))
        self.setWindowTitle(softwareName)

        mainBox.addWidget(splitter_horiz)
        
        self.main_widget.setLayout(mainBox)
        self.setCentralWidget(self.main_widget)
        PyQt4.QtGui.QApplication.setStyle(PyQt4.QtGui.QStyleFactory.create('Plastique')) 
        self.resize(1000, 700)
        self.move(100,75)

        # Center window.  I don't know why this doesn't work!
        
#        qr = self.frameGeometry()
#        cp = PyQt4.QtGui.QDesktopWidget().availableGeometry().center()
#        qr.moveCenter(cp)
#        self.move(qr.topLeft())

        # Connect the idle process timer to fire when there's nothing else going on
        self.connect (self.update_timer,
                      PyQt4.QtCore.SIGNAL ("timeout()"),
                      self.idleProcess)

	#---------------------- Set up timers and threads -----------------------------
	# The timer has been set up to fire a timeout() whenever there aren't any
        # other events going on. Start it now.
        self.update_timer.start ()

	# Create a thread for data acquisition. The thread is a daemon, meaning that
        # when the GUI thread exits, the daemon thread will not keep Python running
        self.my_acq_thread = PolyDAQ_A2D_thread.data_acq_thread (self.OSC_TIMEBASES[self.timebase_box.currentIndex ()][1])

        self.my_acq_thread.daemon = True
        self.my_acq_thread.start ()

	#---------------------------- Set initial values ------------------------------
        # Initially, many of the boxes are grayed out
                  
        self.choose_signals_grp.setEnabled (False)      # Gray out most of the buttons      
        self.time_settings_grp.setEnabled (False)
        self.start_stop_grp.setEnabled (False)
        
        self.measurands = []				# Nothing chosen to be measured yet
        self.serial_port_ready = False		        # The serial port isn't yet ready to use
        self.running = False				# Not taking and displaying data now
        self.serial_string = ""				# String holds characters from serial port

        
        self.tbase_index = self.timebase_box.currentIndex ()
        self.plot_time = self.time_max
        self.time_per_point = self.OSC_TIMEBASES[self.tbase_index][1]
        self.points_per_plot = self.plot_time/self.time_per_point

        self.auto_stop = False
        self.trackYMin = []
        self.trackYMax = []
        self.timeSyncIsOn = False
        self.syncTimeMin = 0.
        self.syncTimeMax = 300.
        self.Num_TC_Chans_ON = 0
        self.Num_Volt_Chans_ON = 0
        self.Num_Strain_Chans_ON = 0



##### CONFIGURE MODULE ==========================================================================
    #
    # Reads POLYDAQ_config.txt and extracts hardware- and course-specific values


    def Configure(self):

        # strip out comments from the file first, and separate comma-separated values
        configList = []
        with open(configFileName, 'r') as f:
            for line in f:
                line = line.split('#',1)[0]
                line = line.rstrip()
                if line != '':
                    configList += line.split(',')

        self.initText = ''
        self.initText+=('Configuration data from PolyDAQ_config.txt:\n')

        # Assign values to variables                defaults as of March 1, 2015:
        self.hardwareName = str(configList[0])      # PolyDAQ 2-4-2 Ver. 2 (just made this up)
        self.initText += ('\nHardware name: ' + self.hardwareName) 
        self.ADC_MAX_READING = int(configList[1])   # 4095 for 12-bit resolution (Currently unused)
        self.initText += ('\nADC Max Reading: ' +  str(self.ADC_MAX_READING))
        self.PD_BAUD = int(configList[2])           # 115200
        self.initText += ('\nPD BAUD: ' +  str(self.PD_BAUD))
        self.file_path = str(configList[3])         # /home/pi/Desktop/PolyDAQ_Data
        self.initText += ('\nFile path: ' +  self.file_path)
        self.Num_TC_Chans = int(configList[4])      # 2
        self.initText += ('\nNo. of  Thermocouple Channels: ' +  str(self.Num_TC_Chans))
        self.Num_Volt_Chans = int(configList[5])    # 4
        self.initText += ('\nNo. of Voltage Channels: ' +  str(self.Num_Volt_Chans))
        self.Num_Strain_Chans = int(configList[6])  # 2
        self.initText += ('\nNo. of Strain Channels: ' +  str(self.Num_Strain_Chans))
        self.Num_Plots = 0                          # track number of graphs to be created

        #Initialize these lists
        self.TC_DAQ_Chan_Codes = []                  # Channel name as recognized by DAQ
        self.TC_Chan_Names = []                 # Channel long name (user can customize in program)
        self.TC_Chan_abbrevNames = []           # Channel abbreviations like 'T1'
        self.TC_Calibration_Slopes = []         # Calibration constant (slope)
        self.TC_Calibration_Offsets = []        # Calibration constant (y-intercept)

                                                # Example: for 2-4-2 board:
                                                # 9, Temperature 1 (C), T1, 1.0, 0.0
                                                # 8,Temperature 2 (C), T2,1.0,0.0

        self.Volt_DAQ_Chan_Codes = []
        self.Volt_Chan_Names = []
        self.Volt_Chan_abbrevNames = []
        self.Volt_Calibration_Slopes = []
        self.Volt_Calibration_Offsets = []
                                                # A,Voltage 1 (V), V1,1.0,0.0
                                                # B,Voltage 2 (V), V2,1.0,0.0
                                                # C,Voltage 3 (V), V3,1.0,0.0
                                                # D,Voltage 4 (V), V4,1.0,0.0
        self.Strain_DAQ_Chan_Codes = []
        self.Strain_Chan_Names = []
        self.Strain_Chan_abbrevNames = []
        self.Strain_Calibration_Slopes = []
        self.Strain_Calibration_Offsets = []
                                                # E,Strain 1 (mV), S1,1.0,0.0
                                                # F,Strain 2 (mV), S2,1.0,0.0

        # These are the Thermocouple configurations...
        listPosition = 7
        if self.Num_TC_Chans >0:
            self.TC_Chan_Title = str(configList[listPosition])     # Thermocouples (Type K: range -100 to 400 C)
            self.initText += ('\nTC Channel Title: ' +  self.TC_Chan_Title)
            self.Num_Plots +=1
            listPosition +=1
            self.TC_Axis_Name = str(configList[listPosition])     # Temperature (<sup>o</sup>C)
            self.initText += ('\nAxis Name: ' +  self.TC_Axis_Name)
            listPosition += 1
            self.TC_min = float(configList[listPosition])         # -100.
            self.initText += ('\nInitial Axis min: ' +  str(self.TC_min))
            listPosition +=1
            self.TC_max = float(configList[listPosition])         # 400.
            self.initText += ('\nInitial Axis max: ' +  str(self.TC_max))
            listPosition +=1
            self.TC_timeAxisName = str(configList[listPosition])
            if self.TC_timeAxisName == 'blank': self.TC_timeAxisName = ''
            self.initText += ('\nTime Axis Label: ' +  str(self.TC_timeAxisName))
            listPosition +=1

            self.initText += ('\nChannel Code, Name, Abbreviation, cal slope, cal. y-int: ')
            for index in range(0, self.Num_TC_Chans):

                self.TC_DAQ_Chan_Codes.append(str(configList[listPosition]))
                listPosition +=1
                self.TC_Chan_Names.append(str(configList[listPosition]))
                listPosition +=1
                self.TC_Chan_abbrevNames.append(str(configList[listPosition]))
                listPosition +=1
                self.TC_Calibration_Slopes.append(float(configList[listPosition]))   
                listPosition +=1
                self.TC_Calibration_Offsets.append(float(configList[listPosition]))        
                listPosition +=1
                self.initText += ('\n'+self.TC_DAQ_Chan_Codes[index]+','+ self.TC_Chan_Names[index] +','+
                                      self.TC_Chan_abbrevNames[index]+','+str(self.TC_Calibration_Slopes[index])
                                      +','+str(self.TC_Calibration_Offsets[index]))
                                      

        if self.Num_Volt_Chans >0:
            self.Volt_Chan_Title = str(configList[listPosition])   # Voltage (range +/- 10V)
            self.initText += ('\nVoltage Channel Title: ' +  self.Volt_Chan_Title)
            self.Num_Plots +=1
            listPosition +=1
            self.Volt_Axis_Name = str(configList[listPosition])  # Voltage (V)
            self.initText += ('\nAxis Name: ' +  self.Volt_Axis_Name)
            listPosition +=1
            self.V_min = float(configList[listPosition])          # -10.
            self.initText += ('\nInitial Axis min: ' +  str(self.V_min))
            listPosition+=1
            self.V_max = float(configList[listPosition])          # 10.
            self.initText += ('\nInitial Axis max: ' +  str(self.V_max))
            listPosition +=1
            self.Volt_timeAxisName = str(configList[listPosition])  # Time (s) (or BLANK!)
            if self.Volt_timeAxisName == 'blank': self.Volt_timeAxisName = ''
            self.initText += ('\nTime Axis Label: ' +  str(self.Volt_timeAxisName))
            listPosition +=1

            self.initText += ('\nChannel Code, Name, Abbreviation, cal slope, cal. y-int: ')
            for index in range(0, self.Num_Volt_Chans):
                self.Volt_DAQ_Chan_Codes.append(str(configList[listPosition]))
                listPosition +=1
                self.Volt_Chan_Names.append(str(configList[listPosition]))
                listPosition +=1
                self.Volt_Chan_abbrevNames.append(str(configList[listPosition]))
                listPosition +=1
                self.Volt_Calibration_Slopes.append(float(configList[listPosition]))
                listPosition +=1
                self.Volt_Calibration_Offsets.append(float(configList[listPosition]))        
                listPosition +=1
                self.initText += ('\n'+self.Volt_DAQ_Chan_Codes[index]+','+ self.Volt_Chan_Names[index] +','+
                          self.Volt_Chan_abbrevNames[index]+','+str(self.Volt_Calibration_Slopes[index])
                          +','+str(self.Volt_Calibration_Offsets[index]))
            
        if self.Num_Strain_Chans >0:
            self.Strain_Chan_Title = str(configList[listPosition]) # Strain Bridge (range +/- 50mV)
            self.initText += ('\nStrain Channel Title: ' +  self.Strain_Chan_Title)
            self.Num_Plots +=1
            listPosition +=1
            self.Strain_Axis_Name = str(configList[listPosition])      # Strain Voltage (mV)
            self.initText += ('\nAxis Name: ' +  self.Strain_Axis_Name)
            listPosition +=1
            self.S_min = float(configList[listPosition])          # -50.
            self.initText += ('\nInitial Axis min: ' +  str(self.S_min))
            listPosition +=1
            self.S_max = float(configList[listPosition])          # 50.
            self.initText += ('\nInitial Axis max: ' +  str(self.S_max))
            listPosition +=1
            self.Strain_timeAxisName = str(configList[listPosition])
            if self.Strain_timeAxisName == 'blank': self.Strain_timeAxisName = ''
            self.initText += ('\nTime Axis Label: ' +  str(self.Strain_timeAxisName))
            listPosition +=1

            self.initText += ('\nChannel Code, Name, Abbreviation, cal slope, cal. y-int: ')
            for index in range(0, self.Num_Strain_Chans):
                self.Strain_DAQ_Chan_Codes.append(str(configList[listPosition]))
                listPosition +=1
                self.Strain_Chan_Names.append(str(configList[listPosition]))
                listPosition +=1
                self.Strain_Chan_abbrevNames.append(str(configList[listPosition]))
                listPosition +=1
                self.Strain_Calibration_Slopes.append(float(configList[listPosition]))
                listPosition +=1
                self.Strain_Calibration_Offsets.append(float(configList[listPosition]))        
                listPosition +=1
                self.initText += ('\n'+self.Strain_DAQ_Chan_Codes[index]+','+ self.Strain_Chan_Names[index] +','+
                          self.Strain_Chan_abbrevNames[index]+','+str(self.Strain_Calibration_Slopes[index])
                          +','+str(self.Strain_Calibration_Offsets[index]))
            

        self.time_min = float(configList[listPosition])       # 0.
        self.initText += ('\nInitial Axis min: ' +  str(self.time_min))
        listPosition +=1
        self.time_max = float(configList[listPosition])       # 300.
        self.initText += ('\nInitial Axis max: ' +  str(self.time_max))
        listPosition +=1

        # Read in Available time bases (rates of data collection)
        # These come in pairs: its name (string) followed by its value (float).
        # e.g., if there are 11 of them:
        # [('0.02s (1 ch max)', 0.02),
        #  ('0.05s (2 ch max)', 0.05),
        #  ('0.1s (4 ch max)' , 1.0),
        #  ('0.2s', 0.2),
        #  ('0.5s', 0.5),
        #  ('1s', 1.0),
        #  ('2s', 2.0),
        #  ('5s', 5.0),
        #  ('10s', 10.0),
        #  ('30s', 30.0),
        #  ('1min', 60.0) ]

        Num_Timebases = int(configList[listPosition])         # e.g., 11
        listPosition +=1

        self.OSC_TIMEBASES = []
        self.initText += ('\n'+str(Num_Timebases)+' timebases: ')

        for index in range (0, Num_Timebases):   # Get Timebase list
            pair = []
            pair.append(str(configList[listPosition])) # Name
            listPosition +=1
            pair.append(float(configList[listPosition])) # Value
            self.OSC_TIMEBASES.append(pair)
            listPosition += 1
            self.initText += ('\n'+pair[0]+','+str(pair[1]))




        #  NEW: not in config file: user now has choice of different time units
        self.OSC_TIMEUNITS = ( ['s', 1.],
                          ['min', 1./60.],
                          ['h', 1./3600.],)

        self.file_name = time.strftime("%a_%m.%d.%y_%I.%M%P")+".csv"
        self.initText += ('\n\nConfiguration complete. (scroll up to view)\n\n\n')

    # End Configure


##### INITIAL SETTINGS GROUP MODULES ======================================================

    # Create Initial Settings group (set up DAQ Port, FileName)

    def createInitialSettingsGroup(self):
        self.init_settings_grp = PyQt4.QtGui.QGroupBox("Initial Settings")
        
        # This combo box chooses a serial port with which to connect
        DAQPortLabel = PyQt4.QtGui.QLabel("DAQ Port:")

       
        self.serial_port_box = PyQt4.QtGui.QComboBox ()
        self.connect (self.serial_port_box,
                      PyQt4.QtCore.SIGNAL ("currentIndexChanged(QString)"),
                      self.set_serial_port)

       
        self.ser_port_list = scan_for_serial_ports ()

        self.serial_port_box.setInsertPolicy (PyQt4.QtGui.QComboBox.InsertAtTop)
        for index in range (0, len (self.ser_port_list)):    
            self.serial_port_box.addItem (self.ser_port_list[index])


        # What are these next two lines for?  The ComboBox, when run on a Pi (not Windows), has
        # a "Pi-culiar" bug: when the user first clicks it, the combobox does nothing. They have
        # to click it again for it to work properly.  These two lines somehow work around
        # this behavior! 

        self.serial_port_box.showPopup()
        self.serial_port_box.hidePopup()    

        # Show Data Filename (and path, though commented out now)
        
#        self.FilePath_lbl = PyQt4.QtGui.QLabel("Data File Folder:")
        self.FileName_lbl = PyQt4.QtGui.QLabel("Data File:")  
#        self.FilePath_txt = PyQt4.QtGui.QLineEdit(self.file_path)
#        self.FilePath_txt.setEnabled(False)
        self.FileName_txt = PyQt4.QtGui.QLineEdit(self.file_name)
        self.FileName_txt.setFixedWidth(190)
        self.FileName_txt.setEnabled(False)
        self.changeFile_btn = PyQt4.QtGui.QPushButton('...')
        PyQt4.QtGui.QToolTip.setFont(PyQt4.QtGui.QFont('SansSerif', 10))
        self.changeFile_btn.setToolTip("Change Data File")
        self.changeFile_btn.setFixedWidth(20)
        self.changeFile_btn.setFixedHeight(18)

        self.connect (self.changeFile_btn,
                      PyQt4.QtCore.SIGNAL ("clicked()"),
                      self.change_file_name)

        layout = PyQt4.QtGui.QGridLayout()
        layout.addWidget(DAQPortLabel,                      0, 0)
        layout.addWidget(self.serial_port_box,              0, 1, 1, 3)
#        layout.addWidget(self.FilePath_lbl,                 2, 0)
#        layout.addWidget(self.FilePath_txt,                 3, 0, 1, 2)
        layout.addWidget(self.FileName_lbl,                 2, 0) 
        layout.addWidget(self.FileName_txt,                 2, 1, 1, 2)
        layout.addWidget(self.changeFile_btn,               2, 3)

#        layout.addWidget(self.change_file_name_btn,         6, 1)
        

        self.init_settings_grp.setLayout(layout)

        return self.init_settings_grp


    # SET SERIAL PORT --------------------------------------------------------------------
    #
    # This method is used to set the serial port to which we're connecting.  It opens
    # (or attempts to open) the port; if successful, the port's ready; if not, an error
    # indication is given.  If the port is successfully opened, the other buttons will
    # be activated.

    def set_serial_port (self, port_text):

            
        # If the index is 0 or less, no valid port was chosen
        if self.serial_port_box.currentIndex () <= 0:
            return

        # Get the port name from the button and update the status message
        port_name = self.ser_port_list[self.serial_port_box.currentIndex ()]

        # Ask the data acquisition thread to attempt to open the serial port. The
        # thread will return a text string indicating if things went well
        [result_string, self.serial_port_ready] = \
                            self.my_acq_thread.set_serial_port (port_name, self.PD_BAUD)

        self.statusBox.append (result_string)
        self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
        self.statusBox.append ('')
        self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
        

#        self.status_label.update ()

        # Activate buttons which can be used with an open port
        if (self.serial_port_ready == True):

            self.choose_signals_grp.setEnabled (True)
            self.time_settings_grp.setEnabled (True)
            self.start_stop_grp.setEnabled (True)
#            self.histogram_btn.setEnabled (True)

        # Make sure the port list is updated in case somebody plugged in a USB port
        # or turned on a Bluetooth device or something like that

        self.serial_port_list = scan_for_serial_ports ()


    # End set_serial_port

    # CHANGE (DATA) FILE NAME ------------------------------------------------------------

    def change_file_name (self):

           
        self.old_name = self.file_name
        old_path = self.file_path
        new_path_plus_name = PyQt4.QtGui.QFileDialog.getSaveFileName (self, "Change Data Filename",
                                                                 old_path + '/', "Data files (*.txt *.csv)")
                
#        if new_path_plus_name == '' and self.runHasBeenClicked:
#            self.run_or_stop()
            

        # separate filename into path and name: +old_name
        for i in range (len(new_path_plus_name)-1, 0, -1):
                   
                   
            if new_path_plus_name[i] == '/':
                self.file_name =  new_path_plus_name [i+1:]
                self.file_path =  new_path_plus_name [:i]
                break

        self.FileName_txt.setText(self.file_name)

        # check if you already saved to this file!  If so, go to self.file_exists...
        if os.path.isfile(self.file_path + '/' + self.file_name) \
           and os.path.getsize(self.file_path + '/' + self.file_name)>0:

            self.file_exists()
                          

    def file_exists(self):

        reply = PyQt4.QtGui.QMessageBox.question(self, 'File Exists',
                             "File Exists! Overwrite?", PyQt4.QtGui.QMessageBox.Yes |
                             PyQt4.QtGui.QMessageBox.No | PyQt4.QtGui.QMessageBox.Cancel)

        if reply == PyQt4.QtGui.QMessageBox.No:
                self.change_file_name()
                
        if reply == PyQt4.QtGui.QMessageBox.Cancel:
            self.cancelClicked = True
            
        return


    # End change_file_name 

    # End of Initial Settings Modules

##### SIGNALS GROUP MODULES ==============================================================
    #
    # This is where the user selects the channels to be measured/observed.

    def createChooseSignalsGroup(self):

        self.choose_signals_grp = PyQt4.QtGui.QGroupBox("Choose Channels to Record")
        boxWidth = 175
        indentSpace = PyQt4.QtGui.QLabel(" ")

        layout = PyQt4.QtGui.QVBoxLayout()

        if self.Num_TC_Chans >0:  # Don't list signals unless they are available!

            TCLabel = PyQt4.QtGui.QLabel(self.TC_Chan_Title)
            layout.addWidget(TCLabel)

            TC_layout = PyQt4.QtGui.QGridLayout()

            if self.Num_TC_Chans >=1:  
                self.check_T1 = PyQt4.QtGui.QCheckBox(self.TC_Chan_abbrevNames[0])
                self.T1_name = self.TC_Chan_Names[0]
                self.T1_nameInput = PyQt4.QtGui.QLineEdit(self.T1_name)
                self.T1_nameInput.editingFinished.connect(self.T1_editFinished)
                self.T1_nameInput.setFixedWidth(boxWidth)
                self.T1_nameInput.setEnabled(False)
                self.connect (self.check_T1, PyQt4.QtCore.SIGNAL ("clicked()"),
                              self.set_measurands)
                TC_layout.addWidget(indentSpace,       0, 0)
                TC_layout.addWidget(self.check_T1,     0, 1)        
                TC_layout.addWidget(self.T1_nameInput, 0, 2)

            if self.Num_TC_Chans >=2:
                self.check_T2 = PyQt4.QtGui.QCheckBox(self.TC_Chan_abbrevNames[1])
                self.T2_name = self.TC_Chan_Names[1]
                self.T2_nameInput = PyQt4.QtGui.QLineEdit(self.T2_name)
                self.T2_nameInput.editingFinished.connect(self.T2_editFinished)
                self.T2_nameInput.setFixedWidth(boxWidth)
                self.T2_nameInput.setEnabled(False)
                self.connect (self.check_T2, PyQt4.QtCore.SIGNAL ("clicked()"),
                              self.set_measurands)
                TC_layout.addWidget(indentSpace,       1, 0)
                TC_layout.addWidget(self.check_T2,     1, 1)
                TC_layout.addWidget(self.T2_nameInput, 1, 2)

            if self.Num_TC_Chans >=3:
                self.check_T3 = PyQt4.QtGui.QCheckBox(self.TC_Chan_abbrevNames[2])
                self.T3_name = self.TC_Chan_Names[2]
                self.T3_nameInput = PyQt4.QtGui.QLineEdit(self.T3_name)
                self.T3_nameInput.editingFinished.connect(self.T3_editFinished)
                self.T3_nameInput.setFixedWidth(boxWidth)
                self.T3_nameInput.setEnabled(False)
                self.connect (self.check_T3, PyQt4.QtCore.SIGNAL ("clicked()"),
                              self.set_measurands)
                TC_layout.addWidget(indentSpace,       2, 0)
                TC_layout.addWidget(self.check_T3,     2, 1)
                TC_layout.addWidget(self.T3_nameInput, 2, 2)

            if self.Num_TC_Chans >=4:
                self.check_T4 = PyQt4.QtGui.QCheckBox(self.TC_Chan_abbrevNames[3])
                self.T4_name = self.TC_Chan_Names[3]
                self.T4_nameInput = PyQt4.QtGui.QLineEdit(self.T4_name)
                self.T4_nameInput.editingFinished.connect(self.T4_editFinished)
                self.T4_nameInput.setFixedWidth(boxWidth)
                self.T4_nameInput.setEnabled(False)
                self.connect (self.check_T4, PyQt4.QtCore.SIGNAL ("clicked()"),
                              self.set_measurands)
                TC_layout.addWidget(indentSpace,       3, 0)
                TC_layout.addWidget(self.check_T4,     3, 1)
                TC_layout.addWidget(self.T4_nameInput, 3, 2)

            layout.addLayout(TC_layout)

        if self.Num_Volt_Chans >0:

            VoltLabel = PyQt4.QtGui.QLabel(self.Volt_Chan_Title)

            layout.addWidget(VoltLabel)

            V_layout = PyQt4.QtGui.QGridLayout()

            if self.Num_Volt_Chans >=1: 
                self.check_V1 = PyQt4.QtGui.QCheckBox(self.Volt_Chan_abbrevNames[0])
                self.V1_name = self.Volt_Chan_Names[0]
                self.V1_nameInput = PyQt4.QtGui.QLineEdit(self.V1_name)
                self.V1_nameInput.editingFinished.connect(self.V1_editFinished)
                self.V1_nameInput.setFixedWidth(boxWidth)
                self.V1_nameInput.setEnabled(False)
                self.connect (self.check_V1,
                              PyQt4.QtCore.SIGNAL ("clicked()"),
                              self.set_measurands)
                V_layout.addWidget(indentSpace,         0, 0)
                V_layout.addWidget(self.check_V1,       0, 1)        
                V_layout.addWidget(self.V1_nameInput,   0, 2)

            if self.Num_Volt_Chans >=2:
                self.check_V2 = PyQt4.QtGui.QCheckBox(self.Volt_Chan_abbrevNames[1])
                self.V2_name = self.Volt_Chan_Names[1]
                self.V2_nameInput = PyQt4.QtGui.QLineEdit(self.V2_name)
                self.V2_nameInput.editingFinished.connect(self.V2_editFinished)
                self.V2_nameInput.setFixedWidth(boxWidth)
                self.V2_nameInput.setEnabled(False)
                self.connect (self.check_V2,
                              PyQt4.QtCore.SIGNAL ("clicked()"),
                              self.set_measurands)
                V_layout.addWidget(indentSpace,         1, 0)
                V_layout.addWidget(self.check_V2,       1, 1)
                V_layout.addWidget(self.V2_nameInput,   1, 2)                

            if self.Num_Volt_Chans >=3:
                self.check_V3 = PyQt4.QtGui.QCheckBox(self.Volt_Chan_abbrevNames[2])
                self.V3_name = self.Volt_Chan_Names[2]
                self.V3_nameInput = PyQt4.QtGui.QLineEdit(self.V3_name)
                self.V3_nameInput.editingFinished.connect(self.V3_editFinished)
                self.V3_nameInput.setFixedWidth(boxWidth)
                self.V3_nameInput.setEnabled(False)
                self.connect (self.check_V3,
                              PyQt4.QtCore.SIGNAL ("clicked()"),
                              self.set_measurands)
                V_layout.addWidget(indentSpace,         2, 0)
                V_layout.addWidget(self.check_V3,       2, 1)
                V_layout.addWidget(self.V3_nameInput,   2, 2)

            if self.Num_Volt_Chans >=4:
                self.check_V4 = PyQt4.QtGui.QCheckBox(self.Volt_Chan_abbrevNames[3])
                self.V4_name = self.Volt_Chan_Names[3]
                self.V4_nameInput = PyQt4.QtGui.QLineEdit(self.V4_name)
                self.V4_nameInput.editingFinished.connect(self.V4_editFinished)
                self.V4_nameInput.setFixedWidth(boxWidth)
                self.V4_nameInput.setEnabled(False)
                self.connect (self.check_V4,
                              PyQt4.QtCore.SIGNAL ("clicked()"),
                              self.set_measurands)
                V_layout.addWidget(indentSpace,         3, 0)
                V_layout.addWidget(self.check_V4,       3, 1)
                V_layout.addWidget(self.V4_nameInput,   3, 2)

            layout.addLayout(V_layout)


        if self.Num_Strain_Chans >0:

            StrainLabel = PyQt4.QtGui.QLabel(self.Strain_Chan_Title)
            layout.addWidget(StrainLabel)                

            S_layout = PyQt4.QtGui.QGridLayout()

            if self.Num_Strain_Chans >=1:
                self.check_S1 = PyQt4.QtGui.QCheckBox(self.Strain_Chan_abbrevNames[0])
                self.S1_name = self.Strain_Chan_Names[0]
                self.S1_nameInput = PyQt4.QtGui.QLineEdit(self.S1_name)
                self.S1_nameInput.editingFinished.connect(self.S1_editFinished)
                self.S1_nameInput.setFixedWidth(boxWidth)
                self.S1_nameInput.setEnabled(False)
                self.connect (self.check_S1,
                              PyQt4.QtCore.SIGNAL ("clicked()"),
                              self.set_measurands)
                S_layout.addWidget(indentSpace,         0, 0)
                S_layout.addWidget(self.check_S1,       0, 1)        
                S_layout.addWidget(self.S1_nameInput,   0, 2)

            if self.Num_Strain_Chans >=2:
                self.check_S2 = PyQt4.QtGui.QCheckBox(self.Strain_Chan_abbrevNames[1])
                self.S2_name = self.Strain_Chan_Names[1]
                self.S2_nameInput = PyQt4.QtGui.QLineEdit(self.S2_name)
                self.S2_nameInput.editingFinished.connect(self.S2_editFinished)
                self.S2_nameInput.setFixedWidth(boxWidth)
                self.S2_nameInput.setEnabled(False)
                self.connect (self.check_S2,
                              PyQt4.QtCore.SIGNAL ("clicked()"),
                              self.set_measurands)
                S_layout.addWidget(indentSpace,         1, 0)
                S_layout.addWidget(self.check_S2,       1, 1)
                S_layout.addWidget(self.S2_nameInput,   1, 2)

            if self.Num_Strain_Chans >=3:
                self.check_S3 = PyQt4.QtGui.QCheckBox(self.Strain_Chan_abbrevNames[2])
                self.S3_name = self.Strain_Chan_Names[2]
                self.S3_nameInput = PyQt4.QtGui.QLineEdit(self.S3_name)
                self.S3_nameInput.editingFinished.connect(self.S3_editFinished)
                self.S3_nameInput.setFixedWidth(boxWidth)
                self.S3_nameInput.setEnabled(False)
                self.connect (self.check_S3,
                              PyQt4.QtCore.SIGNAL ("clicked()"),
                              self.set_measurands)
                S_layout.addWidget(indentSpace,         2, 0)
                S_layout.addWidget(self.check_S3,       2, 1)
                S_layout.addWidget(self.S3_nameInput,   2, 2)

            if self.Num_Strain_Chans >=4:
                self.check_S4 = PyQt4.QtGui.QCheckBox(self.Strain_Chan_abbrevNames[3])
                self.S4_name = self.Strain_Chan_Names[3]
                self.S4_nameInput = PyQt4.QtGui.QLineEdit(self.S4_name)
                self.S4_nameInput.editingFinished.connect(self.S4_editFinished)
                self.S4_nameInput.setFixedWidth(boxWidth)
                self.S4_nameInput.setEnabled(False)
                self.connect (self.check_S4,
                              PyQt4.QtCore.SIGNAL ("clicked()"),
                              self.set_measurands)
                S_layout.addWidget(indentSpace,         3, 0)
                S_layout.addWidget(self.check_S4,       3, 1)
                S_layout.addWidget(self.S4_nameInput,   3, 2)

            layout.addLayout(S_layout)               
      
        self.choose_signals_grp.setLayout(layout)

        return self.choose_signals_grp

    # end createChooseSignalsGroup


    def T1_editFinished(self):
        if self.T1_name != self.T1_nameInput.text():            
            if self.T1_nameInput.text() == '':
                self.statusBox.append ('WARNING! Blank names not allowed.')
                self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
                self.T1_nameInput.setText(self.T1_name)
            else:    self.T1_name = self.T1_nameInput.text()
            self.statusBox.append ('T1 renamed to ' + self.T1_name)
            self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)

    def T2_editFinished(self):
        if self.T2_name != self.T2_nameInput.text():
            if self.T2_nameInput.text() == '':
                self.statusBox.append ('WARNING! Blank names not allowed.')
                self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
                self.T2_nameInput.setText(self.T2_name)
            else:    self.T2_name = self.T2_nameInput.text()
            self.statusBox.append ('T2 renamed to ' + self.T2_name)
            self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)

    def T3_editFinished(self):
        if self.T3_name != self.T3_nameInput.text():
            if self.T3_nameInput.text() == '':
                self.statusBox.append ('WARNING! Blank names not allowed.')
                self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
                self.T3_nameInput.setText(self.T3_name)
            else:    self.T3_name = self.T3_nameInput.text()
            self.statusBox.append ('T3 renamed to ' + self.T3_name)
            self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)

    def T4_editFinished(self):
        if self.T4_name != self.T4_nameInput.text():
            if self.T4_nameInput.text() == '':
                self.statusBox.append ('WARNING! Blank names not allowed.')
                self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
                self.T4_nameInput.setText(self.T4_name)
            else:    self.T4_name = self.T4_nameInput.text()
            self.statusBox.append ('T4 renamed to ' + self.T4_name)
            self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)

    def V1_editFinished(self):
        if self.V1_name != self.V1_nameInput.text():
            if self.V1_nameInput.text() == '':
                self.statusBox.append ('WARNING! Blank names not allowed.')
                self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
                self.V1_nameInput.setText(self.V1_name)
            else:    self.V1_name = self.V1_nameInput.text()
            self.statusBox.append ('V1 renamed to ' + self.V1_name)
            self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)

    def V2_editFinished(self):
        if self.V2_name != self.V2_nameInput.text():
            if self.V2_nameInput.text() == '':
                self.statusBox.append ('WARNING! Blank names not allowed.')
                self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
                self.V2_nameInput.setText(self.V2_name)
            else:    self.V2_name = self.V2_nameInput.text()
            self.statusBox.append ('V2 renamed to ' + self.V2_name)
            self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)

    def V3_editFinished(self):
        if self.V3_name != self.V3_nameInput.text():
            if self.V3_nameInput.text() == '':
                self.statusBox.append ('WARNING! Blank names not allowed.')
                self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
                self.V3_nameInput.setText(self.V3_name)
            else:    self.V3_name = self.V3_nameInput.text()
            self.statusBox.append ('V3 renamed to ' + self.V3_name)

    def V4_editFinished(self):
        if self.V4_name != self.V4_nameInput.text():
            if self.V4_nameInput.text() == '':
                self.statusBox.append ('WARNING! Blank names not allowed.')
                self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
                self.V4_nameInput.setText(self.V4_name)
            else:    self.V4_name = self.V4_nameInput.text()
            self.statusBox.append ('V4 renamed to ' + self.V4_name)
            self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)

    def S1_editFinished(self):
        if self.S1_name != self.S1_nameInput.text():
            if self.S1_nameInput.text() == '':
                self.statusBox.append ('WARNING! Blank names not allowed.')
                self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
                self.S1_nameInput.setText(self.S1_name)
            else:    self.S1_name = self.S1_nameInput.text()
            self.statusBox.append ('S1 renamed to ' + self.S1_name)
            self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)

    def S2_editFinished(self):
        if self.S2_name != self.S2_nameInput.text():
            if self.S2_nameInput.text() == '':
                self.statusBox.append ('WARNING! Blank names not allowed.')
                self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
                self.S2_nameInput.setText(self.S2_name)
            else:    self.S2_name = self.S2_nameInput.text()
            self.statusBox.append ('S2 renamed to ' + self.S2_name)
            self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)

    def S3_editFinished(self):
        if self.S3_name != self.S3_nameInput.text():
            if self.S3_nameInput.text() == '':
                self.statusBox.append ('WARNING! Blank names not allowed.')
                self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
                self.S3_nameInput.setText(self.S3_name)
            else:    self.S3_name = self.S3_nameInput.text()
            self.statusBox.append ('S3 renamed to ' + self.S3_name)
            self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)

    def S4_editFinished(self):
        if self.S4_name != self.S4_nameInput.text():
            if self.S4_nameInput.text() == '':
                self.statusBox.append ('WARNING! Blank names not allowed.')
                self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
                self.S4_nameInput.setText(self.S4_name)
            else:    self.S4_name = self.S4_nameInput.text()
            self.statusBox.append ('S4 renamed to ' + self.S4_name)
            self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)


    # SET MEASURANDS =====================================================================
    #
    # This method sets the channel lists -- both in real-world definitions (like T1)
    # and teh equivalent DAQ code (hexidecimal, like A)

    def set_measurands (self):

        self.measurands = []    # measurand list to be sent to board, PolyDAQ_A2D_thread
        self.slopes = []        # calibration slopes
        self.offsets = []       # calibration offsets (y-intercepts)
        self.measurandsByAbbrev = []
        self.Num_TC_Chans_ON = 0
        self.Num_Volt_Chans_ON = 0
        self.Num_Strain_Chans_ON = 0

        #  This method sets organizes the list of DAQ channels read by the DAQ,
        #  called self.measurands.  The first 'ON' channel will be first on the 
        #  list.  The list will therefore look like ['8', 'A', 'C', etc.], in order.

        if self.Num_TC_Chans >=1:
            if (self.check_T1.isChecked()):
                self.measurandsByAbbrev.append(self.TC_Chan_abbrevNames[0])
                self.measurands.append(self.TC_DAQ_Chan_Codes[0])
                self.slopes.append(self.TC_Calibration_Slopes[0])
                self.offsets.append(self.TC_Calibration_Offsets[0])
                self.Num_TC_Chans_ON +=1
                self.T1_nameInput.setEnabled(True)
            else:
                self.T1_nameInput.setEnabled(False)
                
                

        if self.Num_TC_Chans >=2:
            if (self.check_T2.isChecked()):
                self.measurandsByAbbrev.append(self.TC_Chan_abbrevNames[1])
                self.measurands.append(self.TC_DAQ_Chan_Codes[1])
                self.slopes.append(self.TC_Calibration_Slopes[1])
                self.offsets.append(self.TC_Calibration_Offsets[1])
                self.Num_TC_Chans_ON +=1
                self.T2_nameInput.setEnabled(True)
            else:
                self.T2_nameInput.setEnabled(False)
                
                

        if self.Num_TC_Chans >=3:
            if (self.check_T3.isChecked()):
                self.measurandsByAbbrev.append(self.TC_Chan_abbrevNames[2])
                self.measurands.append(self.TC_DAQ_Chan_Codes[2])
                self.slopes.append(self.TC_Calibration_Slopes[2])
                self.offsets.append(self.TC_Calibration_Offsets[2])
                self.Num_TC_Chans_ON +=1
                self.T3_nameInput.setEnabled(True)
            else:
                self.T3_nameInput.setEnabled(False)
                

        if self.Num_TC_Chans >=4:
            if (self.check_T4.isChecked()):
                self.measurandsByAbbrev.append(self.TC_Chan_abbrevNames[3])
                self.measurands.append(self.TC_DAQ_Chan_Codes[3])
                self.slopes.append(self.TC_Calibration_Slopes[3])
                self.offsets.append(self.TC_Calibration_Offsets[3])
                self.Num_TC_Chans_ON +=1
                self.T4_nameInput.setEnabled(True)
            else:
                self.T4_nameInput.setEnabled(False)
                

        
        if self.Num_Volt_Chans >=1:
            if (self.check_V1.isChecked()):
                self.measurandsByAbbrev.append(self.Volt_Chan_abbrevNames[0])
                self.measurands.append(self.Volt_DAQ_Chan_Codes[0])
                self.slopes.append(self.Volt_Calibration_Slopes[0])
                self.offsets.append(self.Volt_Calibration_Offsets[0])
                self.Num_Volt_Chans_ON +=1
                self.V1_nameInput.setEnabled(True)
                
            else:
                self.V1_nameInput.setEnabled(False)
                

        if self.Num_Volt_Chans >=2:
            if (self.check_V2.isChecked()):
                self.measurandsByAbbrev.append(self.Volt_Chan_abbrevNames[1])
                self.measurands.append(self.Volt_DAQ_Chan_Codes[1])
                self.slopes.append(self.Volt_Calibration_Slopes[1])
                self.offsets.append(self.Volt_Calibration_Offsets[1])
                self.Num_Volt_Chans_ON +=1
                self.V2_nameInput.setEnabled(True)
            else:
                self.V2_nameInput.setEnabled(False)
                

        if self.Num_Volt_Chans >=3:
                
            if (self.check_V3.isChecked()):
                self.measurandsByAbbrev.append(self.Volt_Chan_abbrevNames[2])
                self.measurands.append(self.Volt_DAQ_Chan_Codes[2])
                self.slopes.append(self.Volt_Calibration_Slopes[2])
                self.offsets.append(self.Volt_Calibration_Offsets[2])
                self.Num_Volt_Chans_ON +=1
                self.V3_nameInput.setEnabled(True)
            else:
                self.V3_nameInput.setEnabled(False)
                

        if self.Num_Volt_Chans >=4:
            
            if (self.check_V4.isChecked()):
                self.measurandsByAbbrev.append(self.Volt_Chan_abbrevNames[3])
                self.measurands.append(self.Volt_DAQ_Chan_Codes[3])
                self.slopes.append(self.Volt_Calibration_Slopes[3])
                self.offsets.append(self.Volt_Calibration_Offsets[3])
                self.V4_nameInput.setEnabled(True)
                self.Num_Volt_Chans_ON +=1
            else:
                self.V4_nameInput.setEnabled(False)
                


        if self.Num_Strain_Chans >=1:
                
            if (self.check_S1.isChecked()):
                self.measurandsByAbbrev.append(self.Strain_Chan_abbrevNames[0])
                self.measurands.append(self.Strain_DAQ_Chan_Codes[0])
                self.slopes.append(self.Strain_Calibration_Slopes[0])
                self.offsets.append(self.Strain_Calibration_Offsets[0])
                self.S1_nameInput.setEnabled(True)
                self.Num_Strain_Chans_ON +=1
            else:
                self.S1_nameInput.setEnabled(False)
                

        if self.Num_Strain_Chans >=2:

            if (self.check_S2.isChecked()):
                self.measurandsByAbbrev.append(self.Strain_Chan_abbrevNames[1])
                self.measurands.append(self.Strain_DAQ_Chan_Codes[1])
                self.slopes.append(self.Strain_Calibration_Slopes[1])
                self.offsets.append(self.Strain_Calibration_Offsets[1])
                self.S2_nameInput.setEnabled(True)
                self.Num_Strain_Chans_ON +=1
            else:
                self.S2_nameInput.setEnabled(False)
                

        if self.Num_Strain_Chans >=3:
                
            if (self.check_S3.isChecked()):
                self.measurandsByAbbrev.append(self.Volt_Strain_abbrevNames[2])
                self.measurands.append(self.Strain_DAQ_Chan_Codes[2])
                self.slopes.append(self.Strain_Calibration_Slopes[2])
                self.offsets.append(self.Strain_Calibration_Offsets[2])
                self.S3_nameInput.setEnabled(True)
                self.Num_Strain_Chans_ON +=1
            else:
                self.S3_nameInput.setEnabled(False)
                

        if self.Num_Strain_Chans >=4:

            if (self.check_S4.isChecked()):
                self.measurandsByAbbrev.append(self.Strain_Chan_abbrevNames[3])
                self.measurands.append(self.Strain_DAQ_Chan_Codes[3])
                self.slopes.append(self.Strain_Calibration_Slopes[3])
                self.offsets.append(self.Strain_Calibration_Offsets[3])
                self.S4_nameInput.setEnabled(True)
                self.Num_Strain_Chans_ON +=1
            else:
                self.S4_nameInput.setEnabled(False)
                
        self.statusBox.append ('Channels ' + str(self.measurandsByAbbrev)+ ' ON')
        self.statusBox.append ('(DAQ Channels ' + str(self.measurands)+')')
        self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)

                                    
        # Tell the data taking thread what the measurands are:
        self.my_acq_thread.set_measurands (self.measurands, self.slopes, self.offsets)


    # End Set Measurands


##### TIME GROUP MODULES =================================================================
    #
    # This is where users can select the scan rate, auto or manual stop, and the
    # time units (default: seconds)
      

    def createChooseTimeGroup(self):

        self.time_settings_grp = PyQt4.QtGui.QGroupBox("Choose Time Parameters")
        
        # A combo box which is used to select a time base
        self.scan_rate_lbl = PyQt4.QtGui.QLabel("Scan Rate \n(time/point)")
        self.timebase_box = PyQt4.QtGui.QComboBox()
        self.scan_rate_unit_lbl = PyQt4.QtGui.QLabel("s") 
        self.timebase_box.setInsertPolicy (PyQt4.QtGui.QComboBox.NoInsert)
        for index, blah in enumerate (self.OSC_TIMEBASES):
            self.timebase_box.insertItem (index, self.OSC_TIMEBASES[index][0])

        # This sets the initial timebase to the 5th in the list
        self.timebase_box.setCurrentIndex(5)

    
        # DAQ is stopped manually by the user by default.
        # These buttons allow for manual or auto stop.

        self.manual_stop_btn = PyQt4.QtGui.QRadioButton("Manual stop")
        self.manual_stop_btn.setChecked(True)
        self.auto_stop_btn = PyQt4.QtGui.QRadioButton("Auto stop after")

        self.stop_time_box = PyQt4.QtGui.QSpinBox()
        self.stop_time_box.setRange(0,3600000)
        self.seconds_lbl = PyQt4.QtGui.QLabel("s")

        # Initially, auto stop is disabled
        self.stop_time_box.setEnabled(False)
        self.seconds_lbl.setEnabled(False)

        # A combo box which is used to select the time units...
        self.timeUnits_lbl = PyQt4.QtGui.QLabel("Time Units")
        self.timeUnits_box = PyQt4.QtGui.QComboBox()
        self.timeUnits_box.setInsertPolicy (PyQt4.QtGui.QComboBox.NoInsert)
        for index, blah in enumerate (self.OSC_TIMEUNITS):
            self.timeUnits_box.insertItem (index, self.OSC_TIMEUNITS[index][0])



        # What are these next four lines for?  The ComboBoxes, when run on a Pi, has
        # a "Pi-culiar" bug: when the user first clicks it, the combobox does nothing. They have
        # to click it again for it to work properly.  These two lines somehow work around
        # this behavior! 

        self.timebase_box.showPopup()
        self.timebase_box.hidePopup()

        self.timeUnits_box.showPopup()
        self.timeUnits_box.hidePopup()
        
        self.connect (self.timebase_box,
                      PyQt4.QtCore.SIGNAL ("currentIndexChanged(QString)"),
                      self.set_timebase)

        self.connect (self.manual_stop_btn,
                      PyQt4.QtCore.SIGNAL ("clicked()"),
                      self.auto_or_manual_stop)

        self.connect (self.auto_stop_btn,
                      PyQt4.QtCore.SIGNAL ("clicked()"),
                      self.auto_or_manual_stop)
        
        self.connect (self.stop_time_box,
                      PyQt4.QtCore.SIGNAL ("valueChanged(int)"),
                      self.auto_or_manual_stop)
    

#        self.connect (self.timeUnits_box,
#                      PyQt4.QtCore.SIGNAL ("currentIndexChanged(QString)"),
#                      self.changeTimeUnits)

        
        layout = PyQt4.QtGui.QGridLayout()
                        
        layout.addWidget(self.scan_rate_lbl,              0, 0)
        layout.addWidget(self.timebase_box,               0, 1)
        layout.addWidget(self.manual_stop_btn,            1, 0)
        layout.addWidget(self.auto_stop_btn,              2, 0)
        layout.addWidget(self.stop_time_box,              2, 1)
        layout.addWidget(self.seconds_lbl,                2, 2)

#        layout.addWidget(self.timeUnits_lbl,              3, 0)
#        layout.addWidget(self.timeUnits_box,              3, 1) 
          
        self.time_settings_grp.setLayout(layout)

        return self.time_settings_grp

    #----------------------------------------------------------------------------------
    # This method chooses a timebase -- how quickly data will be recorded.

    def set_timebase (self):
            
            
        self.tbase_index = self.timebase_box.currentIndex ()

        self.my_acq_thread.set_interval (self.OSC_TIMEBASES[self.tbase_index][1])
        self.statusBox.append ('New time base: ' + str(self.OSC_TIMEBASES[self.tbase_index][1])+ " s" )
        self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)

        # Sets plotting parameters for time "window"
        self.plot_time = self.time_max
        self.time_per_point = self.OSC_TIMEBASES[self.tbase_index][1]
        self.points_per_plot = self.plot_time/self.time_per_point

    # Auto or Manual Stop?---------------------------------------------------------------

    def auto_or_manual_stop (self):


        if self.manual_stop_btn.isChecked():  # if manual stop was checked, turn it on and auto off.
            self.auto_stop_btn.setChecked(False)
            self.stop_time_box.setEnabled(False)
            self.seconds_lbl.setEnabled(False)
            self.statusBox.append ('Manual stop selected')
            self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
            self.auto_stop = False
        else:                               # if manual stop was on, turn autostop on.

            self.stop_time_box.setEnabled(True)
            self.auto_stop = True
            self.seconds_lbl.setEnabled(True)
            self.stop_time = self.stop_time_box.value()     
            self.stop_time = self.stop_time_box.value()
            self.statusBox.append ('Auto stop time: '+ str(self.stop_time)+ " s" )
            self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)

#    # Change Time Units ------------------------------------------------------------------
#
#    def changeTimeUnits(self):
#
#        index = self.timeUnits_box.currentIndex ()
#
#        self.timeUnits_symbol = str(self.OSC_TIMEUNITS[index][0])
#        self.timeUnitConversion = float(self.OSC_TIMEUNITS[index][1])
#        self.statusBox.append ('New time units: ' + self.timeUnits_symbol )
#        self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
#
#       # end createChooseTimeGroup


##### RUN/STOP GROUP =====================================================================
    #
    # Really, this is just a button to start or stop the data collection.
        

    def createStartStopGroup(self):
        self.start_stop_grp = PyQt4.QtGui.QGroupBox("Start/Stop")

        self.start_btn = PyQt4.QtGui.QPushButton(unichr(9658))
        self.start_btn.setFixedWidth(45)
        self.start_btn.setFixedHeight(40)
        self.start_btn.setToolTip('Start')
        self.start_btn.setFont(PyQt4.QtGui.QFont('SansSerif', 24))

        self.stop_btn = PyQt4.QtGui.QPushButton(unichr(9632))
        self.stop_btn.setFont(PyQt4.QtGui.QFont('SansSerif', 16))
        self.stop_btn.setToolTip('Stop')
        self.stop_btn.setEnabled(False)
        
        self.stop_btn.setFixedWidth(45)
        self.stop_btn.setFixedHeight(40)

        self.connect (self.start_btn,
                      PyQt4.QtCore.SIGNAL ("clicked()"),
                      self.start_or_stop)

        self.connect (self.stop_btn,
                      PyQt4.QtCore.SIGNAL ("clicked()"),
                      self.start_or_stop)

#        self.startTxt = PyQt4.QtGui.QLabel(' START')
#        self.startTxt.setFixedHeight(10)
        
#        self.stopTxt = PyQt4.QtGui.QLabel('  STOP')
#        self.stopTxt.setFixedHeight(10)
                
        layout = PyQt4.QtGui.QGridLayout()
        layout.addWidget(self.start_btn,      1, 0)
        layout.addWidget(self.stop_btn,      1, 1)
#        layout.addWidget(self.startTxt,      2, 0)
#        layout.addWidget(self.stopTxt,      2, 1)
        
        
        self.start_stop_grp.setLayout(layout)

        return self.start_stop_grp

     # end createStartStopGroup 


    #----------------------------------------------------------------------------------
    # This method responds to a press of the run/stop button, which does different
    # things depending on whether it says 'Run' or 'Stop' at the time it is pressed.

    def start_or_stop (self):

            

            if self.Num_TC_Chans_ON + self.Num_Volt_Chans_ON + self.Num_Strain_Chans_ON == 0:
                    reply = PyQt4.QtGui.QMessageBox.critical(self, 'Error',
                                                             'No channels selected!', PyQt4.QtGui.QMessageBox.Ok)
                    return

            if self.auto_stop and (self.stop_time == 0):
                    reply = PyQt4.QtGui.QMessageBox.critical(self, 'Error',
                                                             'Auto Stop time cannot be zero!', PyQt4.QtGui.QMessageBox.Ok)
                    return



            # If not running, get running right away
            if (self.running == False):



                    # If port is ready, tell the data acquisition thread to get to work
                    if (self.serial_port_ready):

                            

                            # open file and initial text

                            #check if you already saved to this file!
                            if os.path.isfile(self.file_path + '/' + self.file_name) and os.path.getsize(self.file_path + '/' + self.file_name)>0:

                                    self.cancelClicked = False
                                    self.file_exists()
                                    if self.cancelClicked:
                                        return

#                                    reply = PyQt4.QtGui.QMessageBox.question(self, 'File Exists',
#                                                                             "File Exists! Overwrite?", PyQt4.QtGui.QMessageBox.Yes |
#                                                                             PyQt4.QtGui.QMessageBox.No | PyQt4.QtGui.QMessageBox.Cancel)
#
#                                    if reply == PyQt4.QtGui.QMessageBox.No:
#                                            self.change_file_name()
#                                            if self.file_name == self.old_name:
#                                                return
                                            
#########################################################self.old_name = self.file_name
#                                    if reply == PyQt4.QtGui.QMessageBox.Cancel:
#                                        return
                                            


                            self.previous_length = 0    # tells 'idle' method that initial data array is empty;
                                                        # variable used as a way to see if array has been added to.       

                            self.data_file = open (self.file_path + '/' + self.file_name, 'w', 1024)
                            
                            self.data_file.write('PolyDAQ data collection, begun:'+ ','+ time.strftime("%m/%d/%y at %I:%M%P")+'\n')
                            self.data_file.write('time (s)')

                            if self.Num_TC_Chans>=1:
                                if self.check_T1.isChecked(): self.data_file.write(',' + self.TC_Chan_Names[0])

                            if self.Num_TC_Chans>=2:
                                if self.check_T2.isChecked(): self.data_file.write(',' + self.TC_Chan_Names[1])

                            if self.Num_TC_Chans>=3:
                                if self.check_T3.isChecked(): self.data_file.write(',' + self.TC_Chan_Names[2])

                            if self.Num_TC_Chans>=4:
                                if self.check_T4.isChecked(): self.data_file.write(',' + self.TC_Chan_Names[3])
                                
                            if self.Num_Volt_Chans>=1:
                                if self.check_V1.isChecked(): self.data_file.write(',' + self.Volt_Chan_Names[0])

                            if self.Num_Volt_Chans>=2:
                                if self.check_V2.isChecked(): self.data_file.write(',' + self.Volt_Chan_Names[1])

                            if self.Num_Volt_Chans>=3:
                                if self.check_V3.isChecked(): self.data_file.write(',' + self.Volt_Chan_Names[2])

                            if self.Num_Volt_Chans>=4:
                                if self.check_V4.isChecked(): self.data_file.write(',' + self.Volt_Chan_Names[3])

                            if self.Num_Strain_Chans>=1:
                                if self.check_S1.isChecked(): self.data_file.write(',' + self.Strain_Chan_Names[0])

                            if self.Num_Strain_Chans>=2:
                                if self.check_S2.isChecked(): self.data_file.write(',' + self.Strain_Chan_Names[1])

                            if self.Num_Strain_Chans>=3:
                                if self.check_S3.isChecked(): self.data_file.write(',' + self.Strain_Chan_Names[2])

                            if self.Num_Strain_Chans>=4:
                                if self.check_S4.isChecked(): self.data_file.write(',' + self.Strain_Chan_Names[3])
     

                            self.data_file.write('\n')

                            # Reset plots
                            if self.Num_TC_Chans >0:  # if there thermocouples on the board...
                                self.scope_display1.resetPlot(self.Num_TC_Chans)

                            if self.Num_Volt_Chans >0: # if any voltages on board...
                                self.scope_display2.resetPlot(self.Num_Volt_Chans )

                            if self.Num_Strain_Chans >0: # if any strain bridges on board...
                                self.scope_display3.resetPlot(self.Num_Strain_Chans)
                             

                            # Reset numerical displays
                            if self.Num_TC_Chans >=1: self.T1_readout.setText('')
                            if self.Num_TC_Chans >=2: self.T2_readout.setText('')
                            if self.Num_TC_Chans >=3: self.T3_readout.setText('')
                            if self.Num_TC_Chans >=4: self.T4_readout.setText('')
                            
                            if self.Num_Volt_Chans >=1: self.V1_readout.setText('')
                            if self.Num_Volt_Chans >=2: self.V2_readout.setText('')
                            if self.Num_Volt_Chans >=3: self.V3_readout.setText('')
                            if self.Num_Volt_Chans >=4: self.V4_readout.setText('')
                            
                            if self.Num_Strain_Chans >=1: self.S1_readout.setText('')
                            if self.Num_Strain_Chans >=2: self.S2_readout.setText('')
                            if self.Num_Strain_Chans >=3: self.S3_readout.setText('')
                            if self.Num_Strain_Chans >=4: self.S4_readout.setText('')

                            # reset max and min tracker arrays
                            self.trackYMin = 12*[10000.]  #NOTE: up to 12 possible channels!
                            self.trackYMax = 12*[-10000.] #NOTE: up to 12 possible channels!

                                

                            self.my_acq_thread.start_taking_data ()

                            
                            self.start_time = time.time()
                            # Clear the previous plot
                            #self.my_acq_thread.data_lock.acquire ()
                            #self.scope_display.clear ()
                            #self.my_acq_thread.data_lock.release ()# Update the buttons and messages on the GUI
                            self.running = True
                            self.start_btn.setStyleSheet("background-color: #38d408")
                            self.start_btn.setEnabled(False)
                            self.start_btn.update ()
                            self.stop_btn.setEnabled(True)
                            self.statusBox.append ('Acquiring data.')
                            self.statusBox.append ('Recording began '+ time.strftime("%a, %m/%d/%y at %I:%M%P"))
                            self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)
#                            self.status_label.update ()
#                            self.save_btn.setEnabled (True)
#                            self.save_btn.update ()

                            self.init_settings_grp.setEnabled(False)
                            self.choose_signals_grp.setEnabled (False)
                            self.time_settings_grp.setEnabled (False)


            # If we were running, stop running
            else:
                    self.my_acq_thread.stop_taking_data ()
                    self.running = False


                    # close the data file
                    self.data_file.close()
                    

                    # Reset the Start button 
                    
                    self.start_btn.setStyleSheet("background-color: lightgray")
                    self.start_btn.setEnabled(True)
                    self.start_btn.update ()
                    self.stop_btn.setEnabled(False)
                    self.stop_btn.update()
                    self.statusBox.append ('Recording Stopped '+ time.strftime("%a, %m/%d/%y at %I:%M%P"))
                    self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)

                    self.init_settings_grp.setEnabled(True)
                    self.choose_signals_grp.setEnabled (True)
                    self.time_settings_grp.setEnabled (True)

                    # reattach entire array of data to plots, for full plot navigation after stopping 


                    plot_save_channels = []
###################################################################################################################################

                    
                    chanCount = 0  # keeps track of which DAQ channel you're looking at  
                    

                        
                    if self.Num_TC_Chans >=1:      # If at least T1 exists on the board
                        if self.check_T1.isChecked():  # and if it is set to record
                            self.scope_display1.reattachAllData (0,                         # this plot's curve number (recall that
                                                                                            # the plot shows all available channels,
                                                                                            # regardless of whether they are selected)
                                            self.my_acq_thread.time_array,                  # entire time array
                                            self.my_acq_thread.data_array[chanCount])       # extracts just this channel's y-data

                            chanCount +=1 # keep track of where you are in the DAQ channel list

                    if self.Num_TC_Chans >=2:      # If at least T2 exists on the board
                        if self.check_T2.isChecked():  # and if it is set to record
                            self.scope_display1.reattachAllData (1,
                                                 self.my_acq_thread.time_array,
                                                 self.my_acq_thread.data_array[chanCount])  
                            chanCount +=1
                            
                    if self.Num_TC_Chans >=3:      # If at least T3 exists on the board
                        if self.check_T3.isChecked():  # and if it is set to record
                            self.scope_display1.reattachAllData (2,
                                                 self.my_acq_thread.time_array,
                                                 self.my_acq_thread.data_array[chanCount]) 
                            chanCount +=1
                            
                    if self.Num_TC_Chans >=4:      # If at least T4 exists on the board
                        if self.check_T4.isChecked():  # and if it is set to record
                            self.scope_display1.reattachAllData (3, 
                                                 self.my_acq_thread.time_array,
                                                 self.my_acq_thread.data_array[chanCount])  
                            chanCount +=1


                    if self.Num_Volt_Chans >=1:        # If at least V1 exists on the board
                        if self.check_V1.isChecked():  # and if it is set to record
                            self.scope_display2.reattachAllData (0,
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount])
                            chanCount +=1    

                    if self.Num_Volt_Chans >=2:      # If at least V2 exists on the board
                        if self.check_V2.isChecked():  # and if it is set to record
                            self.scope_display2.reattachAllData (1, 
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount]) 
                            chanCount +=1
                            
                    if self.Num_Volt_Chans >=3:      # If at least V3 exists on the board
                        if self.check_V3.isChecked():  # and if it is set to record
                            self.scope_display2.reattachAllData (2,
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount])  
                            chanCount +=1
                            
                    if self.Num_Volt_Chans >=4:      # If at least V4 exists on the board
                        if self.check_V4.isChecked():  # and if it is set to record
                            self.scope_display2.reattachAllData (3,
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount]) 
                            chanCount +=1



                    if self.Num_Strain_Chans >=1:      # If at least S1 exists on the board
                        if self.check_S1.isChecked():  # and if it is set to record
                            self.scope_display3.reattachAllData (0,
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount])
                            chanCount +=1     

                    if self.Num_Strain_Chans >=2:      # If at least S2 exists on the board
                        if self.check_S2.isChecked():  # and if it is set to record
                            self.scope_display3.reattachAllData (1,
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount])  
                            chanCount +=1
                            
                    if self.Num_Strain_Chans >=3:      # If at least S3 exists on the board
                        if self.check_S3.isChecked():  # and if it is set to record
                            self.scope_display3.reattachAllData (2,
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount])  
                            chanCount +=1
                            
                    if self.Num_Strain_Chans >=4:      # If at least S4 exists on the board
                        if self.check_S4.isChecked():  # and if it is set to record
                            self.scope_display3.reattachAllData (3,
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount])
                            chanCount +=1



    #----------------------------------------------------------------------------------
    # This function can only exist for a PolyDAQ 2 with its D/A converter based strain
    # gauge bridge balancers. It asks the PolyDAQ 2 to run an auto-balance on each 
    # bridge.

    def balance_bridges (self):
        response_string = self.my_acq_thread.balance_bridge ('L');
        self.statusBox.append (response_string)
        self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)

        time.sleep (1)

        response_string = self.my_acq_thread.balance_bridge ('M');
        self.statusBox.append (response_string)
        self.statusBox.moveCursor(PyQt4.QtGui.QTextCursor.End)



    #==================================================================================
    # This method is called by the timer whenever there's no other event that needs to
    # run. It grabs data from the serial port if data is available and saves the data
    # in the plot buffer; if it's time to update the plot it does that too.

    def idleProcess (self):

            
        # Only try this stuff if the serial big-banging interface is working
        if self.running: 


            # Check if the data arrays have changed size; if so, update the plots and file
            self.current_length = len(self.my_acq_thread.time_array)
            if (self.current_length > self.previous_length): # if array has grown...

                
                # Display/save latest values
                # This routine 'deconvolutes' the measurand list (self.measurands) and figures out which
                # real-world measurement corresponds.

                self.my_acq_thread.data_lock.acquire ()
                self.current_length = len(self.my_acq_thread.time_array)
                for num in range (self.previous_length, self.current_length):
                    self.data_file.write (str (self.my_acq_thread.time_array[num]))


                    chanCount = 0  # channel count in the truncated channel list (only those actually read)
                    if self.Num_TC_Chans >=1:          # If T1 exists on the board
                        if self.check_T1.isChecked():  # and if it is set to record (ON)
                                                       # (thus is the Zeroth item in the array) 
                            self.T1_readout.setText('{:.4f}'.format((self.my_acq_thread.data_array[chanCount][num])))
                            self.data_file.write(','+str(self.my_acq_thread.data_array[chanCount][num]))
                            self.trackYMin[chanCount] = min(self.trackYMin[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            self.trackYMax[chanCount] = max(self.trackYMax[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            chanCount +=1                             


                    if self.Num_TC_Chans >=2:          # If T2 exists on the board
                        if self.check_T2.isChecked():  # and if it is set to record
                                                       # (thus is the (chanCount)th item in the array)
                            self.T2_readout.setText('{:.4f}'.format((self.my_acq_thread.data_array[chanCount][num])))
                            self.data_file.write(','+str(self.my_acq_thread.data_array[chanCount][num]))
                            self.trackYMin[chanCount] = min(self.trackYMin[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            self.trackYMax[chanCount] = max(self.trackYMax[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            chanCount +=1

                    if self.Num_TC_Chans >=3:          #If T3 exists on the board
                        if self.check_T3.isChecked():  # and if it is set to record
                                                       # (thus is the (chanCount)th item in the array) 
                            self.T3_readout.setText('{:.4f}'.format((self.my_acq_thread.data_array[chanCount][num])))
                            self.data_file.write(','+str(self.my_acq_thread.data_array[chanCount][num]))
                            self.trackYMin[chanCount] = min(self.trackYMin[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            self.trackYMax[chanCount] = max(self.trackYMax[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            chanCount +=1                             


                    if self.Num_TC_Chans >=4:          # If T4 exists
                        if self.check_T4.isChecked():  # and if it is set to record
                                                       # (thus is the (chanCount)th item in the array)
                            self.T4_readout.setText('{:.4f}'.format((self.my_acq_thread.data_array[chanCount][num])))
                            self.data_file.write(','+str(self.my_acq_thread.data_array[chanCount][num]))
                            self.trackYMin[chanCount] = min(self.trackYMin[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            self.trackYMax[chanCount] = max(self.trackYMax[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            chanCount +=1

                    if self.Num_Volt_Chans >=1:        # If V1 exists on the board
                        if self.check_V1.isChecked():  # and if it is set to record
                                                       # (thus is the (chanCount)th item in the array)
                            self.V1_readout.setText('{:.4f}'.format((self.my_acq_thread.data_array[chanCount][num])))
                            self.data_file.write(','+str(self.my_acq_thread.data_array[chanCount][num]))
                            self.trackYMin[chanCount] = min(self.trackYMin[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            self.trackYMax[chanCount] = max(self.trackYMax[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            chanCount += 1
                            

                    if self.Num_Volt_Chans >=2:        # If V2 exists on the board
                        if self.check_V2.isChecked():  # and if it is set to record
                                                       # (thus is the (chanCount)th item in the array)                            
                            self.V2_readout.setText('{:.4f}'.format((self.my_acq_thread.data_array[chanCount][num])))
                            self.data_file.write(','+str(self.my_acq_thread.data_array[chanCount][num]))
                            self.trackYMin[chanCount] = min(self.trackYMin[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            self.trackYMax[chanCount] = max(self.trackYMax[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            chanCount += 1 

                    if self.Num_Volt_Chans >=3:        # If V3 exists on the board
                        if self.check_V3.isChecked():  # and if it is set to record
                                                       # (thus is the (chanCount)th item in the array)                            
                            self.V3_readout.setText('{:.4f}'.format((self.my_acq_thread.data_array[chanCount][num])))
                            self.data_file.write(','+str(self.my_acq_thread.data_array[chanCount][num]))
                            self.trackYMin[chanCount] = min(self.trackYMin[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            self.trackYMax[chanCount] = max(self.trackYMax[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            chanCount += 1 

                    if self.Num_Volt_Chans >=4:        # If V4 exists on the board
                        if self.check_V4.isChecked():  # and if it is set to record
                                                       # (thus is the (chanCount)th item in the array)                            
                            self.V4_readout.setText('{:.4f}'.format((self.my_acq_thread.data_array[chanCount][num])))
                            self.data_file.write(','+str(self.my_acq_thread.data_array[chanCount][num]))
                            self.trackYMin[chanCount] = min(self.trackYMin[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            self.trackYMax[chanCount] = max(self.trackYMax[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            chanCount += 1 

                    if self.Num_Strain_Chans >=1:      # If S1 exists on the board
                        if self.check_S1.isChecked():  # and if it is set to record
                                                        # (thus is the (chanCount)th item in the array)                            
                            self.S1_readout.setText('{:.4f}'.format((self.my_acq_thread.data_array[chanCount][num])))
                            self.data_file.write(','+str(self.my_acq_thread.data_array[chanCount][num]))
                            self.trackYMin[chanCount] = min(self.trackYMin[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            self.trackYMax[chanCount] = max(self.trackYMax[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            chanCount += 1 

                    if self.Num_Strain_Chans >=2:      # If S2 exists on the board
                        if self.check_S2.isChecked():  # and if it is set to record
                                                        # (thus is the (chanCount)th item in the array)                            
                            self.S2_readout.setText('{:.4f}'.format((self.my_acq_thread.data_array[chanCount][num])))
                            self.data_file.write(','+str(self.my_acq_thread.data_array[chanCount][num]))
                            self.trackYMin[chanCount] = min(self.trackYMin[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            self.trackYMax[chanCount] = max(self.trackYMax[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            chanCount += 1 

                    if self.Num_Strain_Chans >=3:      # If S3 exists on the board
                        if self.check_S3.isChecked():  # and if it is set to record
                                                        # (thus is the (chanCount)th item in the array)                            
                            self.S3_readout.setText('{:.4f}'.format((self.my_acq_thread.data_array[chanCount][num])))
                            self.data_file.write(','+str(self.my_acq_thread.data_array[chanCount][num]))
                            self.trackYMin[chanCount] = min(self.trackYMin[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            self.trackYMax[chanCount] = max(self.trackYMax[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            chanCount += 1

                    if self.Num_Strain_Chans >=4:      # If S4 exists on the board
                        if self.check_S1.isChecked():  # and if it is set to record
                                                        # (thus is the (chanCount)th item in the array)                            
                            self.S4_readout.setText('{:.4f}'.format((self.my_acq_thread.data_array[chanCount][num])))
                            self.data_file.write(','+str(self.my_acq_thread.data_array[chanCount][num]))
                            self.trackYMin[chanCount] = min(self.trackYMin[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            self.trackYMax[chanCount] = max(self.trackYMax[chanCount], self.my_acq_thread.data_array[chanCount][num])
                            chanCount += 1                                                                                     

                   
                    self.data_file.write('\n')
                                           
                self.previous_length = self.current_length
                self.my_acq_thread.data_lock.release ()

                # Check whether time-syncing has been triggered, and query the time-axis limits of the plot.
                # If a user changes the sync condition, they will do it on only ONE of the plots.
                # If we can identify which one got changed, that sets the condition for the rest.  The challenge
                # is that the plot modules don't talk to each other.  So this main Gui will be the go-between.         

                
                skipThis = False  # 'skipThis' kicks us out of these IF statements once ONE of these changes happens...
                scrollOn = True # true does nothing... only False is read by updatePlot
                
                if self.Num_TC_Chans >0:    # If Plot 1 exists... get sync conditions from it.

                    timeSyncIsOn_1, syncTimeMin1, syncTimeMax1 = self.scope_display1.isTimeSyncOn()
                    

                    # If time sync is on, and one of Time limits changed...
                    if self.timeSyncIsOn == True and (syncTimeMin1 != self.syncTimeMin or syncTimeMax1!= self.syncTimeMax):
                        if self.my_acq_thread.time_array[-1] - syncTimeMax1 > 3.* self.OSC_TIMEBASES[self.tbase_index][1]:
                            scrollOn = False
                            ####This IF statement fixes a bug.  If the time axes are synchoronized AND the plots are in
                            # scrolling mode, scroling mode would conflict and force scrolling even if the user
                            # panned to an earlier part of the data (and thus, presumably, wanted to look at that data, so
                            # scrolling should be turned off).  To fix this bug, we look to see if the NEW maximum time
                            # limit is significantly earlier that the latest time... at least 3 times the sample rate.
                            # Why?  syncTimeMin1 and syncTimeMax1 is the latest xmin and xmax of the plot.  And if scrolling
                            # is on, xmax will change by the sample rate all the time.  That wound up conflicting with timeSync.
                            # So we needed a way to detect when the user was forcing the time scale to shift over to earlier time,
                            # and thus needed scrolling off.  We then force scrolling off and send that information to
                            # updatePlot (by sending 'scrollOn' to updatePlot().  Whew!  All that coding for one sneaky bug!
                            
                        #...then reset the global time limits
                        [self.syncTimeMin, self.syncTimeMax] = [syncTimeMin1, syncTimeMax1]
                        skipThis = True     # skip any other if statements this round.

                    if self.timeSyncIsOn != timeSyncIsOn_1 and not skipThis:  # If time sync for Plot 1 has changed... on or off...

                        self.timeSyncIsOn = timeSyncIsOn_1  # set the global condition from the new one  

                        # now, if sync has been turned on in plot 1, reset the time axis to this plot's values   
                        if self.timeSyncIsOn == True:  [self.syncTimeMin, self.syncTimeMax] = [syncTimeMin1, syncTimeMax1]

                        skipThis = True     # skip any other if statements this round.

                if self.Num_Volt_Chans >0 and not skipThis:    # If Plot 2 exists... get sync conditions from it.

                    timeSyncIsOn_2, syncTimeMin2, syncTimeMax2 = self.scope_display2.isTimeSyncOn()

                    # If time sync is on, and one of Time limits changed...
                    if self.timeSyncIsOn == True and (syncTimeMin2 != self.syncTimeMin or syncTimeMax2 != self.syncTimeMax):
                        if self.my_acq_thread.time_array[-1] - syncTimeMax2 > 3.* self.OSC_TIMEBASES[self.tbase_index][1]:
                            scrollOn = False
                            
                        
                        #...then reset the global time limits
                        [self.syncTimeMin, self.syncTimeMax] = [syncTimeMin2, syncTimeMax2]
                        skipThis = True     # skip any other if statements this round.

                    if self.timeSyncIsOn != timeSyncIsOn_2 and not skipThis:  # If time sync for Plot 2 has changed... on or off...

                        self.timeSyncIsOn = timeSyncIsOn_2 # ...then make this the new global sync condition, on or off.

                        # now, if sync has been turned on in plot 2, reset the time axis to this plot's values  
                        if self.timeSyncIsOn == True:  [self.syncTimeMin, self.syncTimeMax] = [syncTimeMin2, syncTimeMax2]

                        skipThis = True     # skip any other if statements this round.                    

                
                if self.Num_Strain_Chans >0 and not skipThis:    # If Plot 3 exists... get sync conditions from it.

                    timeSyncIsOn_3, syncTimeMin3, syncTimeMax3 = self.scope_display3.isTimeSyncOn()

                    

                    # If time sync is on, and one of Time limits changed...
                    if self.timeSyncIsOn == True and (syncTimeMin3 != self.syncTimeMin or syncTimeMax3 != self.syncTimeMax):
                        if self.my_acq_thread.time_array[-1] - syncTimeMax3 > 3.* self.OSC_TIMEBASES[self.tbase_index][1]:
                            scrollOn = False
                        
                        #...then reset the global time limits
                        [self.syncTimeMin, self.syncTimeMax] = [syncTimeMin3, syncTimeMax3]
                        skipThis = True     # skip any other if statements this round.
                        

                    if self.timeSyncIsOn != timeSyncIsOn_3 and not skipThis:  # If time sync for Plot 1 has changed... on or off...

                        self.timeSyncIsOn = timeSyncIsOn_3 # ...then make this the new global sync condition, on or off.

                        # now, if sync has been turned on at plot 3, reset the time axis to this plot's values   
                        if self.timeSyncIsOn == True:
                            [self.syncTimeMin, self.syncTimeMax] = [syncTimeMin3, syncTimeMax3]

                        skipThis = True     # skip any other if statements this round.
                
                        
                               
                # Display/save latest values
                plot_save_channels = []

                #Thermocouple Curves: the first channels on the list
                used_channels = 0

                


                # Update the plots and curves.  This will resend their sync conditions as well!
                
                chanCount = 0  # keeps track of which DAQ channel you're looking at
                
                if self.Num_TC_Chans >0: # if plot 1 exists... update plot 1 properties:

                    self.scope_display1.updatePlot (self.my_acq_thread.time_array[-1],      # latest time
                                                    self.Num_TC_Chans_ON,                   # No. of curves to plot
                                                    self.trackYMin[0:self.Num_TC_Chans_ON], # min, max Y-value tracking for 
                                                    self.trackYMax[0:self.Num_TC_Chans_ON], #    autoscale, zoom all Y
                                                    self.timeSyncIsOn,                      # is time axis syncing on?
                                                    self.syncTimeMin, self.syncTimeMax,     #    in that case, time axis limits?
                                                    scrollOn)                               # is plot time scrolling on? 

                    if self.Num_TC_Chans >=1:      # If at least T1 exists on the board
                        if self.check_T1.isChecked():  # and if it is set to record
                            self.scope_display1.updateCurve (0,                             # this plot's curve number (recall that
                                                                                            # the plot shows all available channels,
                                                                                            # regardless of whether they are selected)
                                            self.OSC_TIMEBASES[self.tbase_index][1],        # time per point
                                            self.my_acq_thread.time_array,                  # entire time array
                                            self.my_acq_thread.data_array[chanCount])       # extracts just this channel's y-data
                            chanCount +=1 # keep track of where you are in the DAQ channel list    

                    if self.Num_TC_Chans >=2:      # If at least T2 exists on the board
                        if self.check_T2.isChecked():  # and if it is set to record
                            self.scope_display1.updateCurve (1,
                                                 self.OSC_TIMEBASES[self.tbase_index][1],
                                                 self.my_acq_thread.time_array,
                                                 self.my_acq_thread.data_array[chanCount])  
                            chanCount +=1
                            
                    if self.Num_TC_Chans >=3:      # If at least T3 exists on the board
                        if self.check_T3.isChecked():  # and if it is set to record
                            self.scope_display1.updateCurve (2,
                                                 self.OSC_TIMEBASES[self.tbase_index][1],
                                                 self.my_acq_thread.time_array,
                                                 self.my_acq_thread.data_array[chanCount]) 
                            chanCount +=1
                            
                    if self.Num_TC_Chans >=4:      # If at least T4 exists on the board
                        if self.check_T4.isChecked():  # and if it is set to record
                            self.scope_display1.updateCurve (3, 
                                                 self.OSC_TIMEBASES[self.tbase_index][1],
                                                 self.my_acq_thread.time_array,
                                                 self.my_acq_thread.data_array[chanCount])  

                            chanCount +=1

                if self.Num_Volt_Chans >0: # if plot 2 exists... update plot 2 properties:

                    self.scope_display2.updatePlot (self.my_acq_thread.time_array[-1],
                                    self.Num_Volt_Chans_ON,
                                    self.trackYMin[self.Num_TC_Chans_ON:self.Num_TC_Chans_ON+self.Num_Volt_Chans_ON],
                                    self.trackYMax[self.Num_TC_Chans_ON:self.Num_TC_Chans_ON+self.Num_Volt_Chans_ON],
                                    self.timeSyncIsOn,
                                    self.syncTimeMin, self.syncTimeMax,
                                    scrollOn)

                    if self.Num_Volt_Chans >=1:        # If at least V1 exists on the board
                        if self.check_V1.isChecked():  # and if it is set to record
                            self.scope_display2.updateCurve (0,
                                                    self.OSC_TIMEBASES[self.tbase_index][1],
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount])
                            chanCount +=1 # keep track of where you are in the DAQ channel list    

                    if self.Num_Volt_Chans >=2:      # If at least V2 exists on the board
                        if self.check_V2.isChecked():  # and if it is set to record
                            self.scope_display2.updateCurve (1, 
                                                    self.OSC_TIMEBASES[self.tbase_index][1],
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount]) 
                            chanCount +=1
                            
                    if self.Num_Volt_Chans >=3:      # If at least V3 exists on the board
                        if self.check_V3.isChecked():  # and if it is set to record
                            

                            self.scope_display2.updateCurve (2,
                                                    self.OSC_TIMEBASES[self.tbase_index][1],
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount])  
                            chanCount +=1
                            
                    if self.Num_Volt_Chans >=4:      # If at least V4 exists on the board
                        if self.check_V4.isChecked():  # and if it is set to record
                            self.scope_display2.updateCurve (3,
                                                    self.OSC_TIMEBASES[self.tbase_index][1],
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount]) 

                            chanCount +=1

                                                             
                if self.Num_Strain_Chans >0: # if plot 3 exists... update plot properties:

                    self.scope_display3.updatePlot (self.my_acq_thread.time_array[-1],
                                                    self.Num_Strain_Chans_ON, 
                                                    self.trackYMin[self.Num_TC_Chans_ON+self.Num_Volt_Chans_ON:],
                                                    self.trackYMax[self.Num_TC_Chans_ON+self.Num_Volt_Chans_ON:],
                                                    self.timeSyncIsOn,
                                                    self.syncTimeMin, self.syncTimeMax,
                                                    scrollOn)

                    if self.Num_Strain_Chans >=1:      # If at least S1 exists on the board
                        if self.check_S1.isChecked():  # and if it is set to record
                            self.scope_display3.updateCurve (0,
                                                    self.OSC_TIMEBASES[self.tbase_index][1],
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount])
                            chanCount +=1     

                    if self.Num_Strain_Chans >=2:      # If at least S2 exists on the board
                        if self.check_S2.isChecked():  # and if it is set to record
                            self.scope_display3.updateCurve (1,
                                                    self.OSC_TIMEBASES[self.tbase_index][1],
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount])  
                            chanCount +=1
                            
                    if self.Num_Strain_Chans >=3:      # If at least S3 exists on the board
                        if self.check_S3.isChecked():  # and if it is set to record
                            self.scope_display3.updateCurve (2,
                                                    self.OSC_TIMEBASES[self.tbase_index][1],
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount])  
                            chanCount +=1
                            
                    if self.Num_Strain_Chans >=4:      # If at least S4 exists on the board
                        if self.check_S4.isChecked():  # and if it is set to record
                            self.scope_display3.updateCurve (3,
                                                    self.OSC_TIMEBASES[self.tbase_index][1],
                                                    self.my_acq_thread.time_array,
                                                    self.my_acq_thread.data_array[chanCount])

                            chanCount +=1                    

   #                 self.scope_display1.updatePlot (self.OSC_TIMEBASES[self.tbase_index][1],
   #                                             self.channelsStartAtThisIndex,
   #                                             self.Num_TC_Chans_ON,
   #                                             self.my_acq_thread.time_array,
   #                                             self.my_acq_thread.data_array,
   #                                             self.trackYMin[0:self.Num_TC_Chans_ON],self.trackYMax[0:self.Num_TC_Chans_ON],
   #                                             self.timeSyncIsOn, self.syncTimeMin, self.syncTimeMax, scrollOn
   #                                                 )

                #Voltage Curves: the next channels on the list
#                self.channelsStartAtThisIndex = self.Num_TC_Chans_ON
                #     this tells data_acq_thread to skip the first channels on the list
                                                 
                 
#                if self.Num_Volt_Chans >0: # if voltage plot exists... 
                    
#                    self.scope_display2.updatePlot (self.OSC_TIMEBASES[self.tbase_index][1],
#                                                self.channelsStartAtThisIndex,
#                                                self.Num_Volt_Chans_ON,
#                                                self.my_acq_thread.time_array,
#                                                self.my_acq_thread.data_array,
#                                                self.trackYMin[self.Num_TC_Chans_ON:self.Num_TC_Chans_ON+self.Num_Volt_Chans_ON],
#                                                self.trackYMax[self.Num_TC_Chans_ON:self.Num_TC_Chans_ON+self.Num_Volt_Chans_ON],
#                                                self.timeSyncIsOn,  self.syncTimeMin, self.syncTimeMax, scrollOn
#                                                    )

                #Strain Curves: the next two channels on the list


#                self.channelsStartAtThisIndex = self.Num_TC_Chans_ON + self.Num_Volt_Chans_ON
                 
#                if self.Num_Strain_Chans >0:  # If strain plot exists...

                    
#                    self.scope_display3.updatePlot (self.OSC_TIMEBASES[self.tbase_index][1],
#                                                self.channelsStartAtThisIndex,
#                                                self.Num_Strain_Chans_ON,
#                                                self.my_acq_thread.time_array,
#                                                self.my_acq_thread.data_array,
#                                                self.trackYMin[self.Num_TC_Chans_ON+self.Num_Volt_Chans_ON:],
#                                                self.trackYMax[self.Num_TC_Chans_ON+self.Num_Volt_Chans_ON:],
#                                                self.timeSyncIsOn,  self.syncTimeMin, self.syncTimeMax, scrollOn
#                                                    )

                
                
                       
                # Check the timebase box to figure out how long to sleep
                tbase_index = self.timebase_box.currentIndex ()
                time.sleep (self.OSC_TIMEBASES[self.tbase_index][1] / 5.0)  #was divided by 5


                                   
                # Is it time to auto stop?
                if self.auto_stop and (time.time() > self.start_time + self.stop_time):
                    self.run_or_stop()
                    
        # If it's not time to update, sleep for a little while until it is
        else:
            time.sleep (0.1)




  





    def calibrateBoard(self, event):
        print("calibrate board!")

    

    def plotNavigation(self, event):
        self.navScreen = PyQt4.QtGui.QDialog(self)
        navScreenLayout = PyQt4.QtGui.QVBoxLayout()
        navScreenText = PyQt4.QtGui.QLabel('        Plot Navigation Guide\n\n\
        Mouse Controls:  With the mouse inside the plot axes:\n\n\
                Left-click-and-drag:      zoom window\n\
                Scroll wheel roll:        zoom in/out\n\
                Scroll wheel click:       pan \n\
                Right-click:              undo (previous zoom window)\n\n\
        Y Axis:  Right-click on the axis to: \n\n\
                Zoom all y data\n\
                Manually set the y-axis limits\n\
                Activate AutoScale y (continuous zoom-all-y)\n\n\
        Time Axis: Right-click on the axis to: \n\n\
                Zoom all time data\n\
                Manually set the time axis limits\n\
                Link all time axes (force time window to be \n\
                    same for all three plots)\n\n\
        Time Scrolling:\n\n\
                Data will automatically scroll with time when the time \n\
                exeeds the original limit.  \n\n\
                Note: scrolling will stop if you zoom in to previous data.\n\
                To reactivate scrolling, zoom out or reset the time limits\n\
                to include the latest time data.\n\n\
        Plot Properties: Right-click on a legend item to:\n\n\
                Make a plot invisible\n\
                Change the appearance of the plot line\n\n\
        Splitter Frames:\n\n\
                The plots are separated from each other (as well as the \n\
                controls on the left) by "splitters" (the light dotted lines).\n\
                Click and drag on these to adjust the size of the plots. \n\
                You can even move unused plots out of view.\n\n\
        I wonder if anyone reads these.') 
        navScreenLayout.addWidget(navScreenText)
        okButton = PyQt4.QtGui.QPushButton("OK")
        navScreenLayout.addWidget(okButton)
        okButton.clicked.connect(self.navScreenClose)
        self.navScreen.setLayout(navScreenLayout)

        self.navScreen.setWindowTitle('Plot Navigation Guide')
        self.navScreen.setWindowIcon(PyQt4.QtGui.QIcon('polydaq_icon.png'))

        self.navScreen.show()
        
    def navScreenClose(self):
        self.navScreen.close()
        

    def aboutScreen(self, event):

        about = PyQt4.QtGui.QMessageBox()
        about.information(about, 'About', '        Hardware: '+ self.hardwareName+ ' \n\n\
        by Dr. John Ridgely \n\
        \n\
        Software: '+softwareName+', \n\n\
        by Dr. Glen Thorncroft and Dr. John Ridgely \n\n\
        ',
                          PyQt4.QtGui.QMessageBox.Ok)

        
                        
                       




    # 'Sure you want to quit?' Dialog.-------------------------------------------------
    def closeEvent(self, event):

        if self.running == True:

                messagebox = PyQt4.QtGui.QMessageBox

                reply = messagebox.question(self, 'Warning!',
                                                         "Data Aqcuisition still running! \nAre you sure you want to stop?",
                                                         PyQt4.QtGui.QMessageBox.Yes | PyQt4.QtGui.QMessageBox.No, PyQt4.QtGui.QMessageBox.No)


#                reply = PyQt4.QtGui.QMessageBox.question(self, 'Warning!',
#                                                         "Data Aqcuisition still running! \nAre you sure you want to stop?",
#                                                         PyQt4.QtGui.QMessageBox.Yes | PyQt4.QtGui.QMessageBox.No, PyQt4.QtGui.QMessageBox.No)




                if reply == PyQt4.QtGui.QMessageBox.Yes:
                        # close the data file
                        self.data_file.close()
#                        event.accept()  # works if the X button is clicked, which is an EVENT.  But exiting from the menu is not an event.
                        sys.exit(0)     # this command works, whether it is an event or not
                else:
                        if event == False: return  # if exit is called from the menu, it didn't come from an EVENT!
                        else: event.ignore()


        
        else:
                reply = PyQt4.QtGui.QMessageBox.question(self, 'End Program',
                                                         "Are you sure you want to quit?", PyQt4.QtGui.QMessageBox.Yes |
                                                         PyQt4.QtGui.QMessageBox.No, PyQt4.QtGui.QMessageBox.No)
                if reply == PyQt4.QtGui.QMessageBox.Yes:
#                        event.accept()
                        sys.exit(0)
                else:
                        if event == False: return  # if exit is called from the menu, it didn't come from an EVENT!
                        else: event.ignore()





#======================================================================================
# This is the entry point of the program, the code which runs when one starts the 
# program running. It just sets up the GUI object and makes it go; all the good stuff
# is in the other code. 

if __name__ == '__main__':

    import sys

    app = PyQt4.QtGui.QApplication(sys.argv)
    form = Window()
    form.show()
    sys.exit(app.exec_())
