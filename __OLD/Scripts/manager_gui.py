import tkinter as tk
from PIL import Image, ImageTk
import os

class Gui:
	def StartGui ( self ):
		self.root = tk.Tk ( )
		self.root.title ( "The Card Cave" )
		self.root.geometry ( "1200x900" )

		self.MainCanvas = tk.Canvas ( self.root,bg = "#232323",height=900,width=1200 )
		self.MainCanvas.pack ( )

		padding = 0.02
		cardsize = 0.7

		self.CardFrame = tk.Frame ( self.MainCanvas )
		self.CardFrame.place ( relheight= 1-padding*2, relwidth= cardsize,relx = padding,rely = padding )

		self.DataFrame = tk.Frame ( self.MainCanvas )
		self.DataFrame.place ( relheight= 1-padding*2, relwidth= 1-cardsize-padding*3 ,relx= cardsize+padding*2,rely = padding )
	
	def StartButtons ( self ):
		button = tk.Button ( self.DataFrame, command = self.Valutate )
		button.place ( relwidth=1, relheight= 0.1 )

	def AddCard ( self, name ):
		# Load the image 
		self.image = ImageTk.PhotoImage ( Image.open ( 'WW.png' ) )

		# Create a label to display the image
		image_label = tk.Button(self.CardFrame, image=self.image)
		image_label.place ( relwidth=0.2, relheight=0.2)

		pass
	
	def ShowCards ( self ):
		pass

	def Valutate ( self ):
		print ( "bals" )
		pass

	def __init__ ( self ):
		self.StartGui ( )
		# self.StartButtons ( )

		self.AddCard ( 'Warren Warleader.png' )

		self.root.mainloop ( )


Gui ( )

