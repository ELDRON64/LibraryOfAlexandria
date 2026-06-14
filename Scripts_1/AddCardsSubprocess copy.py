import sys
from Lib.Collection import *
from Lib.FetchImageMagic import *
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from tkinter import scrolledtext
from tkinter import messagebox
import re

print ( f'Adding cards to {sys.argv[1]}' )

## open storage
Coll = Collection ( )
Cards = Coll.get_storage ( sys.argv[1] )

active_set = ''
total = 0

## -------------- ##
##    Formatto    ##
## -------------- ##
# 
# ADDING
# (1) Primo input deve essere ${set} ${number} [${count}] [f ${foil_count}]
# (2) Il Secondo può essere ${number} [${count}] [f${foil_count}]
# nota non usare lo spazio tra numero e f esempio: BLB 100 f10
# dove ${set} è estrapolato dal precedente comando.
#
# REMOVING
# (1) rm ${set} ${number} [${count}] [f ${foil_count}]
# (2) rm ${number} [${count}] [f${foil_count}]
# same usage as before
#
# UNDOING
# if you made a mistake use control+z to undo the last command
#
# se L'imput è vuoto chiude e salva il programma

## dont write to file until end
## take trace of commands and write at the end
## add and remove 

## add SETNAME COUNT FOIL
## rem SETNAME COUNT FOIL
## __UNDO__
## __REDO__ 
commands_used = []

def parseCommand ( comm ) -> tuple[str,int,int]:
	global active_set
	card_name = ''
	count = 1
	foil_count = 0

	if comm == '':
		return ( 0,0,0 )
	
	_tokens = re.split ( ' ', comm )
	tokens = []
	for to in _tokens: 
		if to != '':
			tokens.append ( to )

	if tokens[0].isnumeric ( ) and active_set != '': ## (2)
		card_name = form.format_name ( active_set, tokens[0] )

		try:
			if tokens[1].isnumeric ( ):
				count = int ( tokens[1] )
			elif tokens[1] == 'f':
				foil_count = 1
				count = 0
			elif tokens[1][0] == 'f':
				foil_count = int ( tokens[1][1:] )
				count = 0
			
			if tokens[2][0] == 'f':
				foil_count = int ( tokens[3][1:] )
		except ValueError:
			tk.messagebox.showerror ( title=None, message=f'Insering wrong numbers {comm}' )
		except IndexError:
			pass # for non additional arguments
	else:
		try:
			card_name = form.format_name ( tokens[0], tokens[1] )
			active_set = tokens[0]

			if tokens[2].isnumeric ( ):
				count = int ( tokens[2] )
			elif tokens[2][0] == 'f':
				foil_count = int ( tokens[2][1:] )
				count = 0
			
			if tokens[3][0] == 'f':
				foil_count = int ( tokens[3][1:] )
		except ValueError:
			tk.messagebox.showerror ( title=None, message=f'Insering wrong numbers {comm}' )
		except IndexError:
			pass # for non additional arguments

	return ( card_name, count, foil_count )

def processInput ( _ ):
	global active_set

	inp = input_string.get ( )
	print ( inp )
	input_string.set ( '' )

	card_name, count, foil_count = parseCommand ( inp )

	if card_name == 0:
		window.destroy ( )
		return


	command.configure ( state ='normal' )
	command.insert ( tk.INSERT, inp + '\n' )
	commands_used.append ( inp )

	if ( card_name == 'ERRORCARD' ):
		print ( 'ERRORCARD' )
		command.insert ( tk.INSERT, 'ERRORCARD\n\n')
		command.configure ( state ='disabled' )
		return

	try:
		info = Coll.CardInfo [card_name]
	except KeyError:
		print ( 'ERROR SET' )
		command.insert ( tk.INSERT, 'ERROR SET\n\n')
		command.configure ( state ='disabled' )
		return
	
	command.configure ( state ='disabled' )

	print ( f'{card_name} {count} {foil_count}' )

	log.configure ( state ='normal' )

	if ( foil_count > 0 ):
		log.insert ( tk.INSERT, f'{foil_count}f {info['name']['en']}\n' )
	
	if ( count > 0 ):
		if ( count > 1):
			log.insert ( tk.INSERT, f'{count}x {info['name']['en']}\n' )
		else:
			log.insert ( tk.INSERT, f'{info['name']['en']}\n' )

	log.configure ( state ='disabled' )

	Cards.add ( card_name, count, foil_count )

	## fetch image
	# Load the image 
	image = ImageTk.PhotoImage ( Image.open ( FetchImageMagic ( card_name, Coll ) ).resize((300, int(300*1.4))) )
	image_label.configure ( image=image )
	prices = Coll.CardInfo [card_name]['prices'][card_name]

	text = ''
	if foil_count == 0:
		text = f'You have {count} non foil for {prices['low']:.2f}€ each'
	elif 0 == count:
		text = f'You have {count} foil for {prices['low-foil']:.2f}€ each'
	else:
		text = f'You have {count} non foil for {prices['low']:.2f}€ each\nand {foil_count} foil for {prices['low-foil']:.2f}€ each'

	image_label_label.configure ( text=text )
	image_label.photo = image
	# Create a label to display the image

def processCommand ( _, type='_' ):


def undo ( _ ):
	## get last command
	## pop it remove last line from log 
	## remove cards
	## show last card

	print ( 'undoing' )

	try:
		last_command = commands_used.pop ( )
	except ValueError:
		pass # no more commands

	print ( f'last command {last_command}' )

	card_name, count, foil_count = parseCommand ( last_command )
	remove_result = Cards.remove ( card_name, count, foil_count )

	command.configure ( state ='normal' )
	command.insert ( tk.INSERT, f'undoing command {last_command} : {remove_result}\n' )

	try:
		info = Coll.CardInfo [card_name]
	except KeyError:
		print ( 'ERROR SET' )
		command.insert ( tk.INSERT, 'ERROR SET\n\n')
		command.configure ( state ='disabled' )
		return
	
	command.configure ( state ='disabled' )


	log.configure ( state ='normal' )
	if ( foil_count > 0 ):
		log.insert ( tk.INSERT, f'-{foil_count}f {info['name']['en']}\n' )
	
	if ( count > 0 ):
		if ( count > 1):
			log.insert ( tk.INSERT, f'-{count}x {info['name']['en']}\n' )
		else:
			log.insert ( tk.INSERT, f'-{info['name']['en']}\n' )
	log.configure ( state ='disabled' )

	pass

def redo ( _ ) : processCommand ( _, 'redo' )

window = tk.Tk ( )
window.title ( f'Add Cards to {sys.argv[1]}' )
window.geometry ( '600x600' )
window.bind ( "<Control-KeyPress-z>", undo )
window.bind ( "<Control-KeyPress-r>", redo )

input_string = tk.StringVar ( )
input_field = ttk.Entry ( window, textvariable = input_string )
input_field.bind ( '<Return>', processInput )
input_field.focus ( )
input_field.place ( relx=0.05, rely=0.9, relwidth=0.5, relheight=0.05 )

log = scrolledtext.ScrolledText( window, wrap = tk.WORD )
log.place ( relx=0.6, relwidth=0.35, rely=0.05, relheight=0.9 )
log.configure ( state ='disabled' )

command = scrolledtext.ScrolledText( window, wrap = tk.WORD )
command.place ( relx=0.05, relwidth=0.5, rely=0.8, relheight=0.1 )
command.configure ( state ='disabled' )

image_label = tk.Label( window )
image_label.place ( relx=0.05, rely=0, relwidth=0.5, relheight=0.8 )
image_label_label = tk.Label( window )
image_label_label.place ( relx=0.05, rely=0.75, relwidth=0.5, relheight=0.05 )

window.mainloop ( )

## save files
Coll.dump ( )

tk.messagebox.showinfo ( title=None, message='Closed and saved correctly' )