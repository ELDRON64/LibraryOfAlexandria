import tkinter as tk
import tkinter.simpledialog
from Lib.Collection import *
import threading
import subprocess

window = tk.Tk ( )
window.title ( 'AddCards' )
window.geometry ('300x150')

Adding_Instances = []

def set_set ( ):
	storage = opt.get ( )
	if ( opt.get () == '+ new magic' ):
		name = tk.simpledialog.askstring ( "+ new", "Enter new storage name" )
		print ( name )
		storage = name

	print ( f'Active Storage {storage}')

	## start new istance for the card adder

	thread = threading.Thread ( target = subprocess.run, args = [['python3', f'Scripts/StorageManagement.py', f'{storage}']] )
	thread.start ( )
	Adding_Instances.append ( thread )



# Dropdown options
Options = ['+ new magic','- temp storage']
print ( Collection.get_storages_names ( ) )
Options.extend ( Collection.get_storages_names ( ) )

# Selected option variable  
opt = tk.StringVar ( value = '- temp storage' )

# Dropdown menu  
tk.OptionMenu( window, opt, *Options ).place (relwidth=0.9, rely=0.1, relx=0.05) 
# Button to select set
tk.Button( window, text = 'Select', command = set_set ).place (relwidth=0.9, relheight=0.3, rely=0.6, relx=0.05)

window.mainloop ( )

for instance in Adding_Instances:
	instance.join ( )
