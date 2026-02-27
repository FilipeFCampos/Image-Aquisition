#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 
# ../ELE610/py3/appImageViewer.py
#
#  includes classes: MyGraphicsView, MainWindow
#
#  Simple program that uses Qt to display an image, it has some few options.
#    File menu: Open File, Clear Image, Print Info, and (Close and) Quit
#    Scale menu: Scale 1, Scale Up, and Scale down
#  In the bottom it display the value for pixel that mouse points on (without clicking)
#  It can also print information for many of the attributes used
#  This program does not use numpy or ueye (IDS camera). 
#
# Karl Skretting, UiS, September-October 2018, February 2019, November 2020, June 2022
# KS, August 2024 May use either Qt6 or Qt5
# KS, October 2025 Use mySystem.py

# Example on how to use file:
# (C:\...\Anaconda3) C:\..\py3>activate py12
# (py12) C:\..\py3>python appImageViewer.py
# (py12) C:\..\py3>python appImageViewer.py kart1.png

_appFileName = "appImageViewer"
_author = "Karl Skretting, UiS" 
_version = "2025.11.05"

import sys
# from pathlib import Path  # https://docs.python.org/3/library/pathlib.html 
#
# by KS (UiS)
from mySystem import qt5Exist, qt6Exist, imagePath, findMyImageFile
#
# Qt
if qt6Exist: 
	from PyQt6.QtCore import Qt, QT_VERSION_STR
	from PyQt6.QtGui import QAction, QImage, QPixmap, QTransform
	from PyQt6.QtWidgets import (QApplication, QMainWindow, QFileDialog, QLabel, 
			QGraphicsView, QGraphicsScene, QGraphicsPixmapItem)
	QFileDialog_DontUseNativeDialog = QFileDialog.Option.DontUseNativeDialog  
	QFileDialog_HideNameFilterDetails = QFileDialog.Option.HideNameFilterDetails
	Qt_LeftButton = Qt.MouseButton.LeftButton
	Qt_RightButton = Qt.MouseButton.RightButton
	QImage_Format_Indexed8 = QImage.Format.Format_Indexed8
	QImage_Format_Grayscale8 = QImage.Format.Format_Grayscale8
	QImage_Format_RGB32 = QImage.Format.Format_RGB32
elif qt5Exist:
	from PyQt5.QtCore import Qt, QT_VERSION_STR
	from PyQt5.QtGui import QImage, QPixmap, QTransform
	from PyQt5.QtWidgets import (QApplication, QMainWindow, QAction, QFileDialog, QLabel, 
			QGraphicsView, QGraphicsScene, QGraphicsPixmapItem)
	QFileDialog_DontUseNativeDialog = QFileDialog.DontUseNativeDialog  
	QFileDialog_HideNameFilterDetails = QFileDialog.HideNameFilterDetails
	Qt_LeftButton = Qt.LeftButton
	Qt_RightButton = Qt.RightButton
	QImage_Format_Indexed8 = QImage.Format_Indexed8
	QImage_Format_Grayscale8 = QImage.Format_Grayscale8
	QImage_Format_RGB32 = QImage.Format_RGB32
else:
	print("Importing Qt failed.")
	raise ImportError( f"{_appFileName}: Requires PyQt6 or PyQt5." )
#

class MyGraphicsView(QGraphicsView):
	"""This is the viewer where the image is shown, it is a simple extension of QGraphicsView.
	
	Mouse events are processed in this class.
	Note that this class, mouseMoveEvent, uses some variables belonging to the parent,
	  self.parent().image       is used to find image size, pixel values and image format
	  self.parent().pixelInfo   where the pixel information is shown
	"""
	def __init__(self, scene, parent = None):
		"""Initialize as for the inherited class 'QGraphicView', then set mouse tracking to True."""
		super().__init__(scene, parent)
		self.setMouseTracking(True)
		return
		
	def mousePressEvent(self, event):
		"""Just print where the mouse is when a mouse button is pressed.
		Note that event.pos() gives the location in the view, while (x,y) gives the
		location in the scene, which here corresponds to the pixel index of the pixmap.
		This method is a 'slot' that is called whenever a mouse button is pressed (in the view).
		"""
		posScene = self.mapToScene(event.pos())
		(x,y) = (int(posScene.x()), int(posScene.y()))
		#
		if (event.button() == Qt_LeftButton):
			print("MyGraphicsView.mousePressEvent(): Press LeftButton at:  ", end='') 
		if (event.button() == Qt_RightButton):
			print("MyGraphicsView.mousePressEvent(): Press RightButton at: ", end='')
		print( f"{str(event.pos())}, in scene at (x,y) = ({x},{y})" )
		return 
		
	def mouseMoveEvent(self, event):
		"""Displays position of mouse pointer and, from the QImage object, the pixel color. 
		This method is a 'slot' that is called whenever the mouse moves over the view.
		"""
		p = self.parent()    # gives easy access to parent attributes here
		(w,h) = (p.image.width(), p.image.height())
		posScene = self.mapToScene(event.pos())
		(x,y) = (int(posScene.x()), int(posScene.y()))
		# p.pixmap 
		if ((x >= 0) and (x < w) and (y >= 0) and (y < h)):
			if not p.image.isNull():  
				col = p.image.pixelColor(x, y)
				if (p.image.format() == QImage_Format_Indexed8): 
					(r,g,b,a) = (col.red(), col.green(), col.blue(), col.alpha())
					index = p.image.pixelIndex(x, y)
					p.pixelInfo.setText( f"(x,y) = ({x},{y}):  {index = },   (r,g,b,a) = ({r},{g},{b},{a})" )
				elif (p.image.format() == QImage_Format_RGB32): 
					(r,g,b) = (col.red(), col.green(), col.blue())
					p.pixelInfo.setText( f"(x,y) = ({x},{y}):  RGB32: (r,g,b) = ({r},{g},{b})" )
				elif (p.image.format() == QImage_Format_Grayscale8): 
					p.pixelInfo.setText( f"(x,y) = ({x},{y}):  gray  = {col.value()}" )
				else: 
					(r,g,b,a) = (col.red(), col.green(), col.blue(), col.alpha())
					p.pixelInfo.setText( f"(x,y) = ({x},{y}):  (r,g,b,a) = ({r},{g},{b},{a})" )
			else: 
				p.pixelInfo.setText( f"(x,y) = ({x},{y})" )
		else:
			p.pixelInfo.setText(f"In scene: (x,y) = ({x},{y})") 
		return

	def mouseReleaseEvent(self, event):
		"""Just print when the left or right mouse button is released.
		This method is a 'slot' that is called whenever a mouse button is 
		released (after being pressed in the view).
		"""
		if (event.button() == Qt_LeftButton):
			print("MyGraphicsView.mouseReleaseEvent():  Left Button released.")
		elif (event.button() == Qt_RightButton):
			print("MyGraphicsView.mouseReleaseEvent():  Right Button released.")
		#end if
		return
#end class MyGraphicsView

class MainWindow(QMainWindow):    #  and QMainWindow inherits QWidget
	"""MainWindow class for this simple image viewer.
	"""
	def __init__(self, fName="", parent=None):
		"""Initialize the main window object with title, location and size,
		an empty image, scene and view, labels for status and position information.
		A file name 'fName' may be given as input (from command line when program is started)
		and if so the file (an image) will be opened and displayed.
		"""
		# print( f"File {_appFileName}:  (debug) first line in __init__()" )
		super().__init__(parent) 
		self.scaleUpFactor = 1.4142135623730951   # 2 or sqrt(2.0)=1.4142135623730951
		self.image = QImage()        # a null image
		self.scene = QGraphicsScene()
		self.view = MyGraphicsView(self.scene, parent=self)
		#
		# layout, resizeEvent place the view and the labels at the bottom
		self.status = QLabel('Open image to display it.', parent = self)
		self.pixelInfo = QLabel(' ', parent = self)
		self.initMenu()  # menu is needed before (!) self.openFile(..)
		self.setGeometry(150, 50, 1400, 800)  # initial window position and size
		#
		if isinstance(fName, str) and (fName != ""):
			self.openImageFile(fName)
		#
		if (not self.image.isNull()): 
			self.setWindowTitle( f"{_appFileName} : {fName}" )
		else:
			self.setWindowTitle(_appFileName)
		#
		self.setMenuItems() 
		# print( f"File {_appFileName}:  (debug) last line in __init__()" )
		return
	
	def resizeEvent(self, arg1):
		"""Make the size of the view follow any changes in the size of the main window.
		This method is a 'slot' that is called whenever the size of the main window changes.
		"""
		self.view.setGeometry( 0, 25, self.width(), self.height()-60 ) 
		self.status.setGeometry(5, self.height()-32, (self.width()//2)-10, 30) 
		self.pixelInfo.setGeometry((self.width()//2)+5, self.height()-32, (self.width()//2)-10, 30) 
		return
	
	def initMenu(self):
		"""Set up the menu for main window: 
		File with Open, Clear, Print (information), and (Close and) Quit, 
		Scale with '1', '+', and '-'.
		"""
		# print( f"File {_appFileName}:  (debug) first line in initMenu()" )
		a = self.qaOpenFile = QAction('Open file', self)
		a.setShortcut('Ctrl+O')
		a.triggered.connect(self.openImageFile) 
		a = self.qaSaveFile = QAction('Save file', self)
		a.setShortcut('Ctrl+S')
		a.triggered.connect(self.saveImageFile)
		a = self.qaClearImage = QAction('Clear image', self)
		a.setShortcut('Ctrl+C')
		a.setToolTip('Remove the current image item from scene.')
		a.triggered.connect(self.clearImage) 
		a = qaPrintInfo = QAction('Print info', self)
		a.setShortcut('Ctrl+P')
		a.triggered.connect(self.printInfo)
		a = qaQuitProgram = QAction('Quit', self)
		a.setShortcut('Ctrl+Q')
		a.setToolTip('Close and quit program')
		a.triggered.connect(self.quitApp)
		#
		a = self.qaScaleOne = QAction('scale 1', self)
		a.setShortcut('Ctrl+1')
		a.triggered.connect(self.scaleOne)
		a = self.qaScaleUp = QAction('scale Up', self)
		a.setShortcut('Ctrl++')
		a.triggered.connect(self.scaleUp)
		a = self.qaScaleDown = QAction('scale Down', self)
		a.setShortcut('Ctrl+-')
		a.triggered.connect(self.scaleDown)
		#
		# menuBar is a function in QMainWindow class, returns a QMenuBar object
		self.mainMenu = self.menuBar()  
		self.fileMenu = self.mainMenu.addMenu('&File')
		self.fileMenu.addAction(self.qaOpenFile)
		self.fileMenu.addAction(self.qaSaveFile)
		self.fileMenu.addAction(self.qaClearImage)
		self.fileMenu.addAction(qaPrintInfo)
		self.fileMenu.addAction(qaQuitProgram)
		self.fileMenu.setToolTipsVisible(True)
		#
		scaleMenu = self.mainMenu.addMenu('&Scale')
		scaleMenu.addAction(self.qaScaleOne)
		scaleMenu.addAction(self.qaScaleUp)
		scaleMenu.addAction(self.qaScaleDown)
		#
		# print( f"File {_appFileName}: (debug) last line in initMenu()" )
		return
	
	# methods that may be used by several of the menu actions
	def setMenuItems(self):
		"""Enable/disable menu items as appropriate.
		"""
		isOK = not self.image.isNull()
		self.qaSaveFile.setEnabled(isOK)
		self.qaClearImage.setEnabled(isOK)
		self.qaScaleOne.setEnabled(isOK)
		self.qaScaleUp.setEnabled(isOK)
		self.qaScaleDown.setEnabled(isOK) 
		return
		
	def showImageOnScene(self):  
		"""Copy self.image to a pixmap object and show it on scene
		"""
		if (not self.image.isNull()):
			# clear the scene
			for item in self.scene.items():      # remove all items in scene
				if item.parentItem() is None:    # skip child items
					self.scene.removeItem(item)  # as this also removes child items
			#
			pixmap = QPixmap.fromImage(self.image)
			self.scene.addPixmap(pixmap)    
			self.scene.setSceneRect(0, 0, pixmap.width(), pixmap.height())
			self.scaleOne() 
		#
		return 
	
	# Methods for open, save and close image file
	def openImageFile(self, fName=""):   
		"""Open an image file as QImage object and if ok update self.image and show image.
		Look for the file in fName in current directory, in home directory
		and also in my image directory and its sub-directories
		"""
		print(f"openImageFile() started, {fName=}" )   # starts with fName=False ???
		# we suppose format is given by 4 last chars of fName.lower()
		# as given: https://doc.qt.io/qt-6/qpixmap.html#reading-and-writing-image-files 
		qtReadFormats = ['.bmp', '.cur', '.gif', '.ico', 'jfif', 'jpeg', '.jpg', \
		                 '.pbm', '.pgm', '.png', '.ppm', '.svg', 'svgz', '.xbm', '.xpm']
		#
		if (not isinstance(fName,str)) or (fName == ""):
			fName, used_filter = QFileDialog.getOpenFileName(
					parent=self, 
					caption="Open image file", 
					directory=str(imagePath), 
					filter="JPG files (*.jpg);;BMP files (*.bmp);;PNG files (*.png);;All files (*)", 
					options=QFileDialog_DontUseNativeDialog  # | QFileDialog_HideNameFilterDetails
			)
		# 
		fPath = findMyImageFile(fName)   
		#
		if fPath.is_file():
			fName = str(fPath)
			if fName[-4:].lower() in qtReadFormats: 
				if self.image.load(fName): 
					print(f"Image {fName} is loaded from disk")
					self.showImageOnScene()  
					self.setWindowTitle( f"{_appFileName} : {fName}")
					self.status.setText(f"Image, (w,h) = ({self.image.width()},{self.image.height()})")
				else:
					print(f"Image {fName} was not loaded from disk" )
					self.setWindowTitle( f"openImageFile: error for file {fName}")  
				#
				self.setMenuItems() 
			else: 
				print(f"File {fName} is probably not an image file that can be loaded in Qt")
		else:
			print(f"File {fName} does not exist (can not be found)")
		# 
		return
	
	def saveImageFile(self):
		"""Use the Qt QFileDialog.getSaveFileName to select file to save image into.
		Then save the QImage object in self.image into this file.
		"""
		fName, used_filter = QFileDialog.getSaveFileName(
				parent=self, 
				caption="Save image file as", 
				directory=str(imagePath), 
				filter="JPG files (*.jpg);;BMP files (*.bmp);;PNG files (*.png);;All files (*)", 
				options=QFileDialog_DontUseNativeDialog  # | QFileDialog_HideNameFilterDetails
		)
		if (fName != ""): 
			if self.image.save(fName):
				print(f"Saved image into file {fName}")
				self.setWindowTitle(f"{_appFileName} : {fName} is saved")
				self.status.setText(f"Image, (w,h) = ({self.image.width()},{self.image.height()})")
			else:
				print("Failed to save image into file {fName}")
			#end if
		#end if  
		return
		
	def clearImage(self):
		"""Move the current image to prevImage and clear scene, view and image
		"""
		if not self.image.isNull(): 
			self.image = QImage()    # a new empty image 
		# 
		self.scene = QGraphicsScene(parent=self)  # clear scene
		self.view.setScene(self.scene) 
		self.setWindowTitle(_appFileName)
		self.status.setText('Open a new image to show it')
		self.setMenuItems() 
		return
	
	def quitApp(self):
		"""Quit application (program).
		"""
		print( "Close the main window and quit app." )
		self.close()   # the correct way to quit, is as (upper right) window frame symbol "X" 
		return
		
	# Methods for actions on the Scale-menu, which modify the view transform
	def scaleOne(self):
		"""Scale to 1, i.e. set the transform to identity matrix
		"""
		if not self.image.isNull():
			self.view.setTransform(QTransform())  # identity
		return
	
	def scaleUp(self):
		"""Scale up the view by factor set by 'self.scaleUpFactor'
		"""
		if not self.image.isNull():
			self.view.scale(self.scaleUpFactor, self.scaleUpFactor)  
		return
		
	def scaleDown(self):
		"""Scale down the view by factor set by 1.0/'self.scaleUpFactor'
		"""
		if not self.image.isNull():
			self.view.scale(1.0/self.scaleUpFactor, 1.0/self.scaleUpFactor)  
		return
	
	def printInfo(self):
		"""Print some general (debug) information for the program and the image."""
		print( "Print some elements of MainWindow(QMainWindow) object.")
		print( f"imagePath             = {str(imagePath)}" )
		print( f"self               = {str(self)}" )
		print( f"  .parent()          = {str(self.parent())}" )
		print( f"  .pos()             = {str(self.pos())}" )
		print( f"  .size()            = {str(self.size())}" )
		print( f"  .scaleUpFactor     = {str(self.scaleUpFactor)}" )
		print( f"self.view          = {str(self.view)}" )
		print( f"  .parent()          = {str(self.view.parent())}" )
		print( f"  .scene()           = {str(self.view.scene())}" )
		print( f"  .pos()             = {str(self.view.pos())}" )
		print( f"  .size()            = {str(self.view.size())}" )
		t = self.view.transform()
		print( f"  .transform()       = {str(t)}" )
		print( f"    .m11, .m12, .m13   = [{t.m11():5.2f}, {t.m12():5.2f}, {t.m13():5.2f}, " )
		print( f"    .m21, .m22, .m23   =  {t.m21():5.2f}, {t.m22():5.2f}, {t.m23():5.2f}, " )
		print( f"    .m31, .m32, .m33   =  {t.m31():5.2f}, {t.m32():5.2f}, {t.m33():5.2f} ]" )
		print( f"self.scene         = {str(self.scene)}" )
		print( f"  .parent()          = {str(self.scene.parent())}" )
		print( f"  .sceneRect()       = {str(self.scene.sceneRect())}" )
		print( f"  number of items    = {len(self.scene.items())}" )
		if len(self.scene.items()):
			print( f"  first item         = {str(self.scene.items()[0])}" )
		print( f"self.image         = {str(self.image)}" )
		if not self.image.isNull():
			print( f"  .size()            = {str(self.image.size())}" )
			print( f"  .width()           = {str(self.image.width())}" )
			print( f"  .height()          = {str(self.image.height())}" )
			print( f"  .depth()           = {str(self.image.depth())}" )
			print( f"  .hasAlphaChannel() = {str(self.image.hasAlphaChannel())}" )
			print( f"  .format()          = {self.image.format()}" )
		#end if image
		return

#end class MainWindow

if __name__ == '__main__':
	print( f"{_appFileName}: (version {_version}), using Qt {QT_VERSION_STR}" )
	mainApp = QApplication(sys.argv)
	if (len(sys.argv) >= 2):
		mainWin = MainWindow(fName=sys.argv[1])
	else:
		mainWin = MainWindow()
	mainWin.show()
	if qt6Exist:
		sys.exit(mainApp.exec())
	else:
		sys.exit(mainApp.exec_())
	