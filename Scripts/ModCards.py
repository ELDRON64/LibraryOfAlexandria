import tkinter as tk
import tkinter.simpledialog
from Lib.Collection import *
import threading
import subprocess

window = tk.Tk ( )
window.title ( 'AddCards' )

Adding_Instances = []

def set_set ( ):
	storage = opt.get ( )
	if ( opt.get () == '+ new magic' ):
		name = tk.simpledialog.askstring ( "+ new", "Enter new storage name" )
		print ( name )
		storage = name

	print ( f'Active Storage {storage}')

	## start new istance for the card adder

	thread = threading.Thread ( target = subprocess.run, args = [['python3', f'Scripts/AddCardsSubprocess.py', f'{storage}']] )
	thread.start ( )
	Adding_Instances.append ( thread )



# Dropdown options
Options = ['+ new magic']
print ( Collection.get_storages_names ( ) )
Options.extend ( Collection.get_storages_names ( ) )

# Selected option variable  
opt = tk.StringVar ( value = '+ new magic' )  

# Dropdown menu  
tk.OptionMenu( window, opt, *Options ).pack ( )  
# Button to select set
tk.Button( window, text = 'Select', command = set_set ).pack()  

window.mainloop ( )

for instance in Adding_Instances:
	instance.join ( )
