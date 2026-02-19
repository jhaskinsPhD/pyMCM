# -*- coding: utf-8 -*-
"""
List Tools I use a lot... 

@author: jhask
"""
import os 
import sys 
import numpy as np 
import pandas as pd 
from collections import defaultdict
import inspect
import re

def append_to_dict_list(ddict_in, key, values, allow_dupes:bool=False): 
    """Function to add values to a key in ddict that points to a list!""" 
    ddict=ddict_in.copy() 
    
    if type(values) !=list: values=[values]
    
    if key not in list(ddict.keys()): 
        ddict[key]=values 
    else: 
        ddict[key]=ddict[key]+values
        
    if allow_dupes is False: 
        ddict[key]=np.unique(ddict[key]).tolist() 
        
    return ddict


def _parse_filename(filename, quiet:bool=True): 
    """Function to take some input string of a filename and seperate it into its 
    path, extension, and actual name. Helper function for "check_filename()." 
    """
    # Split filename into name/ extension: 
    [path_and_name,oext] = os.path.splitext(filename)
    
    # Split the file minus its extnsion (if it has one) into the savepath & name 
    opath, oname= os.path.split(path_and_name)
    
    # Print intput/ output if quiet is False: 
    if quiet is False: 
        print("Original Filename = '{}'".format(filename))
        print("    path='{}'\n    name='{}'\n    ext='{}'".format(opath,oname,oext))
        
    return opath, oname, oext
    

def check_filename(filename:str='', default_name:str= '', ext:str='', 
                   savepath:str='', overwrite: bool=False, return_full:bool=False,
                   quiet: bool =True): 
    """ Highly flexible function to check if a file path is valid, if that file 
    exists already, with options to rename the file following some naming 
    convention with an updated version # if you don't want to overwrite the existing file. 
    
    INPUTS: 
    -------
    
            (1) filename     - STR with filename. Valid forms for this can inlude path/extension or not: 
                            
                '/path/to/my_file.txt' - name with path and extension  
                'my_file.txt'          -  name with extension 
                'my_file'              - name without path or extension
            
            (2) default_name - (OPTIONAL) STR with a "default" filename. Accepted forms for this can 
                                inlude path/ extension or not, as above. 
       
            (3)  ext         - (OPTIONAL) STR of the file's extension. NOTE: If this arg is 
                                not passed, either 'filename ' or 'default_name' must contain 
                                the extension of the file. 
                            
            (4) savepath    - (OPTIONAL) STR with path of the file.NOTE: If this arg is 
                                not passed, either 'filename ' or 'default_name' must contain 
                                the path of the file. 
                                
            (5) overwrite    - (OPTIONAL) BOOLEAN indicating whether you'd like  to overwrite 
                                the file if it exists. Default is FALSE which will create a new 
                                file with a version # string attached to it like my_file_v3.txt
            
            (6) return_full  - (OPTIONAL) BOOLEAN  indicating whether you'd like to return
                                a STR with the absolute path to the file+ext (if True) or 
                                if you'd like to return a list containing the [path, file+ext]. 
                                Default is to return a list seperating path from file... 
                                
            (7) quiet        - (OPTIONAL) BOOLEAN indicating whether or not to print 
                                "pass" + filename or not. Default is set to FALSE (suppress "pass" output).
    
    OUTPUT: 
    ------- 
        EITHER:                                
               [savepath, filename+ext] - LIST with (updated) strings if return_full=FALSE (DEFAULT) 
        OR: 
                savepath+filename+ext   - STR of absolute path to file if return_full=TRUE
            
    REQUIRED Libraries: 
    -------------------
        import os 
        import sys 
        import re 
        import inspect 
    
    CUSTOM FUNCTIONS CALLED: 
    ------------------------
        _parse_filename() function in pyMCM_utils.py as of 10/12/23
        
    AUTHOR: 
    -------
        Prof. Jessica D. Haskins    GitHub: @jhaskinsPhD  Email: jessica.haskins@utah.edu
    
    CHANGE LOG: 
    ----------
    1/18/2022    JDH Created 
    7/19/2022    JDH add "quiet" option. 
    10/12/2023   JDH added user input parsing errors, updated version # creation using regex, 
                    & updated default "savepath" to be set to directory of the script calling this function
                    + drastically updated documnetation. Now depends on regex & inspect libraries. 
    
    """
    ###############################################################################################
    # (A) Parse user inputs for erros & figure out what combo of name/path/extension options were used
    ###############################################################################################
    using_default=False # Set boolean to indicate if we're using the default name (vs the filename)... initally False!
    opath=None
    
    # (A1) Determine if the user passed input to savepath or not & set opath if they did to 'savepath' 
    if len(savepath) ==0:
        opath_defined=False 
    else:
        opath=savepath; opath_defined=True
            
    # (A2) If the user didn't pass "filename", but did pass a default_name, set filename to default_name:  
    if len(filename)==0 and len(default_name) >0: 
        filename=default_name; using_default=True; 
    
    # (A3) If they didn't specify either a filename or a default name, throw an error
    elif len(filename)==0 and len(default_name)==0: 
        raise ValueError("INPUT ERROR (A.3) in check_filename(): \n"
                         "   You must specify either 'filename' or a 'default_name' as input arguements.").with_traceback(sys.exc_info()[2])
    
    # Create string to define whether you're using 'default_name' or 'filename' as input... 
    inp_type='default_filename'if using_default is True else 'filename' 
    
    # Parse the filename to see if it has a path/name/extension attached to it! 
    ipath, name_only, iext = _parse_filename(filename)
    
    # Set boolean to indicate if the filename contains a path or not.. 
    path_in_filename=True  if len(ipath)>0 else False 
    
    # (A.4) Check parsed extension, make sure it matches input to "ext", and that some extension is defined! 
    if len(ext) > 0: 
        # (A.4.1) If user passed input for ext, remove spaces and make sure it has the 
        #     period in front of it in the "ext" var for the file's extension...
        ext='.' +ext.strip() if (('.' not in ext) or (ext.strip()[0]!='.')) else ext.strip()
        
        # (A.4.2) Throw an error if the parsed extension doesn't match the input extension! 
        if len(iext) > 0 and ext != iext: 
            raise ValueError("INPUT ERROR (A.4.2) in check_filename():\n"+
                             "    You passed inconsistent extensions in the input for '"+inp_type+"',  and 'ext'.\n"+
                             "        '"+inp_type+"' = '"+filename+"\n"+
                             "        'ext' = '"+ext+"'\n"
                             "    Check_filename() thinks: '"+iext +"' != '"+ext+"'.").with_traceback(sys.exc_info()[2])
    
    # (A.4.3)If no extension was passed, used iext as the extension!
    if len(ext)==0 and len(iext) >0: ext=iext
    
    # (A.4.4) Throw an error if no file extension can be found: 
    elif len(ext)==0 and len(iext)==0: 
        raise ValueError("INPUT ERROR (A.4.4) in check_filename():\n"+
                         "    You must include the extension of the file you wish to 'check' for one of the following input arguements: \n"+
                         "       (1)'filename'\n"+
                         "       (2) 'default_name'\n"+
                         "       (3) 'ext'").with_traceback(sys.exc_info()[2])
    
    ###########################################################################
    # (B) Figure out the file's path, name, and extension! 
    ###########################################################################
    
    # (B.1) If no savepath is defined and there IS a path in the filename, use that as opath... 
    if opath_defined is False and path_in_filename is True: 
        opath=ipath; opath_defined=True        
    
    # (B.2) If there is NOT a path in the filename/default_name set opath to the path 
    #       of the file that called this function. 
    if opath_defined is False and path_in_filename is False: 
            
        # Get the filename of the script that called this function: 
        parent_filename=inspect.stack()[1].filename
                
        # Set opath to the path of the parent script & tell the rest of the code we found opath! 
        opath, dum= os.path.split(parent_filename); opath_defined=True
                
        # Print warning that we arbitrarily set the savepath...
        raise Warning("No 'savepath' could be found in the input args. It will be set it to the following path,\n"+
                      "    corresponding to that of the script that called check_filename(): \n\n"+
                      "savepath = '"+opath+"'")
    
    if opath_defined is False: 
        raise ValueError('DEBUGGING ISSUE: The path to the file in check_filename() was not ever assigned... ')

    # Check that the output path actually exists! 
    if not os.path.exists(opath): 
        raise NotADirectoryError("In check_filename(), the following parsed directory of the file to 'check' does not exist: \n\n"+ 
                                 "   path_checked ='"+opath+"'\n\n"+
                                 "Your inputs this was parsed from were: \n"
                                 "   "+inp_type+" = '"+filename+"'\n"+ 
                                 "   savepath = '"+savepath+"'\n\n"+
                                 "If the path_checked looks wrong compared to these, its an issue within check_filename()...").with_traceback(sys.exc_info()[2])
                                 
    # Define the absolute path of the file you're checking... 
    fullname=os.path.join(opath,name_only+ext)
    
    ###########################################################################
    # (C) Do file overwriting / renaming if asked... 
    ###########################################################################
    n=1; #initialize counter variable! 
    
    # If/ While what we have set "fullname" to exits already ...  
    while os.path.isfile(fullname):

        ##########  C.1 Delete file if it exists & "overwrite" is True ########
        if overwrite is True:
            os.remove(fullname); just_file=name_only+ext
            
        ##########  C.2 Otherwise append a version # to the file ##############
        else:
            # Use a regex string to pull out the last version # of file
            # This regex looks for 1+ # following "_v" ... Pulls out ['39'] from 'my_file_v39.txt'
            last_ver=re.findall(r'_v([0-9]+)',name_only)
            
            # C.2.1 If the file exists but does NOT have a version #, then add one! 
            if len(last_ver) == 0: 
                just_file=name_only+'_v'+str(n)+ext
            
            # C.2.2 If the file exists and DOES have a version number already... 
            else: 
                # Update version # to be +1 and convert to a string. 
                new_ver='_v'+str(np.int32(last_ver[0]) +n)
                                 
                # Then get the old name, without the version #, and update "just_file"
                just_file=name_only.split('_v'+last_ver[0])[0]+new_ver
            
            # After changing the filename accordingly, update "fullname" to check if it exists! 
            fullname=os.path.join(opath,just_file)
            
        n=n+1 # Update counter variable! 
            
        # You now havea valid (unique) file path, name, extension combo!
        if os.path.isfile(fullname) is False: break 
    
    ###########################################################################
    # (D) Prep Output
    ###########################################################################
    
    # Print "PASS" info once we get here if asked... 
    if quiet is False: print('Check_filename() found no errors for:'+ fullname)
    
    # Decide what to return to the user... 
    if return_full is True: 
        return fullname
    
    else: # Have to add '/' after opath because pullit it out with os doesn't keep it & 
          # os.path.join() adds it for us when we make fullname...  
        return [opath+'/', just_file]


def str_multi_replace(string:str, baddies, rep_all:str=''): 
    """ Replace multiple items in a string. 
    
    Inputs:
    -------
        string = str you want to replace items in. 
        baddies- list of chars to replace with rep_all or 
                 dict where keys are items to replace and values are replacements. 
        rep_all= str to replace items in list baddies with. Not relevant if baddies is dict. 
        
    Author: 
    -------
        Dr. Jessica D. Haskins    GitHub: @jhaskinsPhD  Email: jhaskins@alum.mit.edu
    
    Change Log: 
    ----------
    1/14/2022    JDH Created 
    """
    if type(baddies)==type(list()):  # If baddies is a list: 
        for item in baddies: 
            string=string.replace(item, rep_all)
    else:  # If baddies is a dict! 
        for key in list(baddies.keys()):
            string=string.replace(key, baddies[key])
        
    return string 


def enforce_list_inds(inds,list_ofs):
    """Return items in a list from a list of their indices.
    Mostly used when taking indices from unq2List(rxn_list) and 
    applying them in K,GStr, F lists.
    
    Author: 
    -------
        Dr. Jessica D. Haskins    GitHub: @jhaskinsPhD  Email: jhaskins@alum.mit.edu
    
    Change Log: 
    ----------
    1/14/2022    JDH Created 
    """ 
    
    out=[];# Empty list to hold things for output. 
    
    # Loop over all items turn into arrays so we can index them and append to out
    for item in list(list_ofs): 
        this_list=[]; 
        this_list= [item[i] for i in list(inds) if item[i] not in this_list]
        out.append(this_list)

    return out


def flatten_nested_list(list_in, drop_dupes=False): 
    """Function to take a nested list and flatten into a 1d list.
    
    Author: 
    -------
        Dr. Jessica D. Haskins    GitHub: @jhaskinsPhD  Email: jhaskins@alum.mit.edu
    
    Change Log: 
    ----------
    1/14/2022    JDH Created 
    """ 
    if len(list_in) > 0: 
        is_nested=True if type(list_in[0]) ==type(['v','d']) else False 
        if is_nested is True: 
            list_out=[]; 
            if drop_dupes is True: 
                [list_out.append(r) for list_i in list_in for r in list_i if r not in list_out]
            else: 
                [list_out.append(r) for list_i in list_in for r in list_i]
        else: 
            list_out=list_in 
    else: 
        list_out=[]
            
    return list_out


def convert_nested_list_2arr(nested_list_in): 
    """Function to turn a nested list into an np.array of the same size. 
    Nested lists shorter than the max will have None as their vals.
    
    Author: 
    -------
        Dr. Jessica D. Haskins    GitHub: @jhaskinsPhD  Email: jhaskins@alum.mit.edu
    
    Change Log: 
    ----------
    1/14/2022    JDH Created 
    """
    
    # Create array full of None that is the same len as the nested_list_in, 
    #but as wide as the longest nested list. 
    n_cols=max([len(item) for item in nested_list_in])
    out=np.full([len(nested_list_in), n_cols], None)
    
    for ind,item in enumerate(nested_list_in): 
        for v,val in enumerate(item): 
            out[ind,v]=val
            
    return out 


def drop_dupes(listy): 
    """Function to return a list with no dupes.
    
    Author: 
    -------
        Dr. Jessica D. Haskins    GitHub: @jhaskinsPhD  Email: jhaskins@alum.mit.edu
    
    Change Log: 
    ----------
    1/14/2022    JDH Created 
    
    """ 
    dupes=list_dupes(listy, thresh=0) # List of where eveything is. 
    
    list_out=[]
    for unq in dupes.keys(): 
        first= dupes[unq][0]
        list_out.append(listy[first])
    
    return list_out


def list_dupes(seq, thresh=1): 
    """Finds the location of ALL DUPLICATES in a list in a single pass.
    returns a dictionary with keys= all duplicate values and values = index in seq.
    
    Author: 
    -------
        Dr. Jessica D. Haskins    GitHub: @jhaskinsPhD  Email: jhaskins@alum.mit.edu
    
    Change Log: 
    ----------
    1/14/2022    JDH Created 
    """
    out=dict({}); tally = defaultdict(list)
    
    # Nothing is a list. 
    if all([ type(item)!= type(list()) for item in seq]) : 
        [tally[item].append(i) for i,item in enumerate(seq)]
    else: 
        # If the values in seq are a list, then join them together with a comma 
        # because dict keys can't be lists they must be strings.
        for i,item in enumerate(seq):
            skip=False
            if type(item)==type(list()) and len(item) > 1: 
                item=','.join([str(it) for it in item])
            elif type(item)==type(list()) and len(item)==1: item=item[0] 
            elif type(item)==type(list()) and len(item)<1: skip=True 
            if skip is False: tally[item].append(i)
    
    out= {key:locs for key,locs in tally.items() if len(locs)>thresh}

    return  out


def find_in_list(val2find, inlist, replace_with='', drop_all=False, drop_first=False,
                 match_i=None, match_if_contains=False, partial_match=False): 
    """ Function to find a value within a list, and return all indcies of that match 
    Options include returning a list with all matches to val2find dropped,
    or a list with just the first occurance dropped, or a list with that value replaced with 
    replace_with. 
    
    If you're looking for a match within a list (e.g. if val2find is a list!),
    then use match_i to set the index of where the val2find should be located in the inlist.
    
    Match if contains will return a match to any item in inlist which contains a partial match to val2find.
    
    Author: 
    -------
        Dr. Jessica D. Haskins    GitHub: @jhaskinsPhD  Email: jhaskins@alum.mit.edu
    
    Change Log: 
    ----------
    1/14/2022    JDH Created 
    
    """
    outlist=inlist; indx=[];  # Set the output to the input list. Pop values later if found. 

    # Returns dictionary of all items in inlist where keys are the items and values are the index! 
    inds2all= list_dupes(inlist, thresh=0) 
    
    # If you're trying to find a list within a list!... 
    # then join the target list in the same way list_dupes(in_list).. with commas.
    if type(val2find)==type(list()): 
        if len(val2find) >1: # only do it if you list has more than one item in it. 
                val2find=','.join([str(it) for it in val2find])
        else: #Otherwise find the one value that's in that list! 
            if len(val2find)==1: val2find=val2find[0] 
    
    # If the user wants an exact match and the key of it is in the inds2all. then get its index. 
    if val2find in inds2all.keys() and match_if_contains is False: 
            indx=inds2all[val2find] # List of indices of match to this val
    elif partial_match is True: 
         indx=[inds2all[ky] for ky in list(inds2all.keys()) if val2find in ky] # See if any of the keys contain your val. 
         if len(indx) > 0:  indx=flatten_nested_list(indx)
        
    if match_if_contains is True: 
        indx=[inds2all[key] for key in inds2all if val2find in key.split(',')]
        if len(indx) >0:  indx=flatten_nested_list(indx, drop_dupes=True)
    
    # Replace val2find with replace_with... 
    if replace_with != '' and  (len(indx)>0):
        for ind in indx: outlist[ind]=replace_with 
    
    # Remove ALL occurances of the match from the input list. 
    if drop_all is True and  (len(indx)>0):
        indx.sort(reverse=True) # Sort in decending order (biggest first!!!) 
        if (match_i is None):
            [outlist.pop(i) for i in indx ]
        else: 
            [outlist.pop(i[match_i]) for i in indx]
        
    # Remove only the first occurance of the match from the input list. 
    # or the match at match_i from the input list... 
    if (drop_first is True) and (len(indx)>0):
        indx.sort(); # Either drop first or put match_i in as the "first" to drop... 
        if match_i is not None: indx.pop(match_i); indx.insert(match_i)
        outlist.pop(indx[0])
                
    if ((drop_all is True) or (drop_first is True)) and (len(outlist) == len(inlist)): 
        sys.exit("ERROR in find_in_list(): Couldn't find val2find in inlist.")
        
    return indx, outlist


def drop_indxs_from_lists(lists, indxs): 
    """Function to take a list of indexes, and drop them from a list of lists.
    
    Author: 
    -------
        Dr. Jessica D. Haskins    GitHub: @jhaskinsPhD  Email: jhaskins@alum.mit.edu
    
    Change Log: 
    ----------
    1/14/2022    JDH Created 
    
    """
    if len(indxs) > 0: 
        lists_out=[];
        for list_i in lists: 
            list_o=[list_i[i] for i in range(0, len(list_i)) if i not in indxs]
        
            lists_out.append(list_o)
    else: 
        lists_out= lists 
        
    return list(lists_out) 


def get_split_add(lists, to_add=None, parse_chars:bool=False): 
    """Function to take two comma delimited strings, and combine them without dupes.
    Also can remove "[" or "'" left from lists --> str conversions(?) using parse_char.
    
    Author: 
    -------
        Dr. Jessica D. Haskins    GitHub: @jhaskinsPhD  Email: jhaskins@alum.mit.edu
    
    Change Log: 
    ----------
    1/14/2022    JDH Created 
    """
    
    combo=[]
    for listy in lists: 
        split=listy.split(',')
        combo=combo+split
            
    if parse_chars is True: 
        ok=[]
        for st in combo: 
                for bad in ['[',']',"'", ' '] : st=st.replace(bad, '')
                ok.append(st)
    else: 
        ok=combo
                    
    alls=[]; # Get list without dupes of everything in one and two. 
    [alls.append(value) for value in ok if value not in alls]
        
    if to_add is not None: 
        [alls.append(item) for item in to_add]
        
    alls.sort()
    
    as_str=','.join(alls) # Join it back with commas. 
    if as_str[0]==',': as_str=as_str[1:]
    
    return as_str


def move_lists(items, from_lists, to_lists) :
    """Function to move an item from one list to another.
    
    Author: 
    -------
        Dr. Jessica D. Haskins    GitHub: @jhaskinsPhD  Email: jhaskins@alum.mit.edu
    
    Change Log: 
    ----------
    1/14/2022    JDH Created 
    """
    
    if type(from_lists[0]) == type(['']):
        for i,val in enumerate(items): 
            if val in from_lists[i]: from_lists[i].remove(val)
            if val not in to_lists[i]: to_lists[i].append(val)
    else: 
        for val in items: 
            if val in from_lists: from_lists.remove(val)
            if val not in to_lists: to_lists.append(val)
        
    return [from_lists, to_lists]


def mod_list_as_str(str_list, add=None, remove=None, prefix='', suffix='', ignore=[]): 
    """Function to take a delimited strings, and add or remove anything in the 
    list add or the list remove... Can also add prefixes or suffixes to items in str list.
    Ignore is a list of items in the list not to add a prefix or suffix to.
    
    Author: 
    -------
        Dr. Jessica D. Haskins    GitHub: @jhaskinsPhD  Email: jhaskins@alum.mit.edu
    
    Change Log: 
    ----------
    1/14/2022    JDH Created 
    
    """
    if type(ignore)==str: ignore=[ignore]
    split=str_list.split(',')
        
    ok=[]
    for st in split: 
        for bad in ['[',']',"'", ' '] : st=st.replace(bad, '')
        ok.append(st)

    if add is not None: [ok.append(item) for item in add]
        
    if remove is not None: [ok.remove(item) for item in remove]
        
    if prefix !='': ok= [prefix+item if item not in ignore else item for item in ok ]
    if suffix !='': ok= [item+suffix if item not in ignore else item for item in ok ]
    
    as_str=','.join(ok) # Join it back with commas. 
    if as_str[0]==',': as_str=as_str[1:]
    
    return as_str

    
def dict2df(dat_in=dict({}), full_file='', savepath='', filename='', reverse:bool=False, 
            split_on_comma=False, parse_chars=False):
    """Function to take a dictionary and save it as a df in an xlsx file. 
    Easy way to save lists of varying lens in a easy to read excel. OR do vice-versa!
    
    Author: 
    -------
        Dr. Jessica D. Haskins    GitHub: @jhaskinsPhD  Email: jhaskins@alum.mit.edu
    
    Change Log: 
    ----------
    1/14/2022    JDH Created """
    
    # Set savepath to the path of the script if none is given & no abs path is given
    if full_file=='':
        if savepath == '': savepath = os.path.dirname(os.path.abspath(__file__))
        full_file=savepath+filename
    if reverse ==False:  # Turn dict into a df with 2 cols: Key and Value.
        df=pd.DataFrame(); df['Key']=[' ']*len(dat_in); df['Value']= [' ']*len(dat_in)
        ind=0
        for key in dat_in: 
            listy=dat_in[key]
            
            listy.sort()
            df.at[ind,'Key']= key
            df.at[ind,'Value']=listy
            ind=ind+1
            
        df.to_excel(full_file+'.xlsx', engine="openpyxl",)
        print("Data Saved at: {}".format(full_file+'.xlsx'))                                            
        
        return df 
    else:  # Turn df into a Dict! 
        df_in=pd.read_excel(full_file+'.xlsx', engine="openpyxl", index_col= 0)
        
        if len(df_in.columns)<2: 
            sys.exit('Error in dict2df(): Function only works on dfs with at least 2 columns.')
        
        dict_out=dict({}); key_col=df_in.columns[0]; val_col=df_in.columns[1]
        for i in df_in.index:
            #Get "key" and "value", and strip spaces... 
            key=str(df_in.loc[i,key_col]); key=key.replace(' ', '')
            value= df_in.loc[i,val_col];  
            if type(value) ==str: value=value.replace(' ', '')
            
            # Remove weird characters if asked... 
            if parse_chars is True: 
                for bad in ["'",'[',']','"']:   
                    if type(value) ==str: value=value.replace(bad, '')
                    key=key.replace(bad, '')
            
            # Split value string on commas if asked... 
            if split_on_comma is True and type(value)==str: 
                listy=value.split(',') # Turn into list
                listy.sort()
            else:
                listy=value
        
            dict_out[key]=listy 
            
        return dict_out
  
    
def reverse_dict(dict_in): 
    """Function to reverse a dictionary, values:keys, takes care of dupes in values.
    
    Author: 
    -------
        Dr. Jessica D. Haskins    GitHub: @jhaskinsPhD  Email: jhaskins@alum.mit.edu
    
    Change Log: 
    ----------
    1/14/2022    JDH Created 
    
    """ 
    keys=list(dict_in.keys())
    values=list(dict_in.values())
    
    # Get dictionary that has a unique value in the dict as keys and 
    # their indices in the original dict as the values! 
    dupe_vals=list_dupes(values, thresh=0)
    
    dict_out=dict({})
    for k in list(dupe_vals.keys()): # Loop over unique values in orig dict... 
        get_all=[]; # Get a list of all the keys that have this value. 
        for ind in dupe_vals[k]: get_all.append(keys[ind]) 
        
        if len(get_all)==1: 
            # And assign the value as key that had the value (not a list if len==1) 
            dict_out[k]= get_all[0]
        else: 
            # And assign the value as a list of the keys that had the value! 
            dict_out[k]= get_all 

    return dict_out


def strcol_to_list(df,namecol,listcol):
    """Function to parse a column saved as a "string list" and return it as an actual list in the df"""
    columns=list(df.columns)
    old_vals=df[listcol].tolist(); 
    df=df.drop(columns=listcol)
    df[listcol]=list([list([''])])*len(df[namecol])
    
    for c,cmpd in enumerate(df[namecol].tolist()): 
        # Get the string list column values of this compound .... 
        strlist=old_vals[c]
       
        # Replace '[' and ']' around items! 
        strlist=str_multi_replace(strlist,['[',']',"'",'"',' '], '')
        as_list=strlist.split(',') 
        df.at[c,listcol]=as_list
    df=df[columns]
    return df 


def convert_precursor_col_to_list(df, verbose:bool=False):
    
    # Define "row_type" (actually column type for us!) 
    row_type=dict({'Precursors':'str_minus_spaces'})
    for col in list(df.columns): 
        if col!='Precursors': row_type[col]='keep' 
    
    df_in=df.copy(); indx=0  # Keep a copy of the input df, initialize counter. 
    
    # Now loop over columns and convert only the Precursor column to a list! 
    df_out= df_in.apply(_strlist_2_list, row_type=row_type, verbose=verbose, indx=indx,axis=0)
    
    return df_out


def _remove_leading_and_trailing_spaces(stritem):
    while True: # Remove leading spaces 
        if len(stritem) > 0: 
            if stritem[0] ==' ': stritem=stritem[1:]
            else: break 
        else: break 
        
    while True:  # Remove trailing spaces 
        if len(stritem) > 0: 
            if stritem[-1] ==' ': stritem=stritem[0:-1]
            else: break 
        else: break 
    
    return stritem 


def _strlist_2_list(df_row:str, row_type:dict, indx:int=0, verbose:bool=False):
    """Pointer function to use in df.apply() that converts lists stored as strings 
    in a dataframe into a comma delimited list with extra "list" characters removed."""
    
    for row in df_row.index: 
        stritem=df_row[row]
        # If the row isn't empty and its "type" isn't "keep" ... then pass to 
        # function to convert the string to a list 
        if row_type[df_row.name]!='keep' and type(stritem)==str:
            if len(stritem) > 0:
                as_list, indx =_convert_single_list(stritem, df_row.name, row_type, indx=indx, verbose=verbose)
                df_row.at[row]= as_list 
                indx=indx+1

    return df_row


def _convert_single_list(stritem:str, row:str, row_type:dict, indx:int=0, verbose:bool=False): 
    """Function to convert a string list to a list depending on "row_type" passed for "row". """
    ls= list([]) 
    
    # Remove leading or trailing spaces: 
    stritem= _remove_leading_and_trailing_spaces(stritem)

    seps=["', '", "','" , '", "', '","']
    
    # If there's a comma seperating list values of str items in this stritem ... 
    if stritem[0]=='[' and stritem[-1]==']' and any([sep in stritem for sep in seps]) and len(ls) ==0 :
        # Set inds to remove leading/trailing ' or " ... 
        ind=2 if (stritem[1]=="'" and stritem[-2]=="'") or (stritem[1]=='"' and stritem[-2]=='"') else 1 
        
        split=False # Now split the string on the seperator char it contains  & don't split twice!  
        for sep in seps: 
            if sep in stritem[ind:-1*ind] and split==False:
                ls= stritem[ind:-1*ind].split(sep); split = True 
                
        if split==False: 
            print('Could not find seperator in list for ', row, indx, '   stritem="'+stritem[ind:-1*ind]+'"'); sys.exit() 
            
    # If there's commas in this, but nothing is surrounded by " or ' in the list (for numeric lists ...) then sep on comma! 
    elif stritem[0]=='[' and stritem[-1]==']' and all([sep not in stritem for sep in seps]) and ', ' in stritem and len(ls) ==0 : 
       
        # If you can, go ahead and remove all the spaces! 
        if row_type[row] != 'str': stritem=stritem.replace(' ','') 
        
        # Set inds to remove leading/trailing ' or " ... 
        ind=2 if (stritem[1]=="'" and stritem[-2]=="'") or (stritem[1]=='"' and stritem[-2]=='"') else 1 
        
        if row_type[row] != 'str':
            ls= stritem[ind:-1*ind].split(',');
        else: 
            ls= stritem[ind:-1*ind].split(', ');
            
    # If there's NO comma seperating list values in this string (e.g. it's a len 1 list! ) 
    elif stritem[0]=='[' and stritem[-1]==']' and all([sep not in stritem for sep in seps]) and ', ' not in stritem and len(ls) ==0 : 
        ind=2 if (stritem[1]=="'" and stritem[-2]=="'") or (stritem[1]=='"' and stritem[-2]=='"') else 1 
        ls=[stritem[ind:-1*ind]]
    elif len(ls) ==0: 
        if verbose is True: print('WARNING: Could not seperate values in', row , indx, 'into list...') 
        sys.exit()
        ls=stritem;
    
    if ls==list(['']) and row_type[row] not  in ['str','str_minus_spaces']: ls=list([])
    
    # Turn strings of numbers into floats or ints depeneding on row_type! 
    if row_type[row]=='int':
        ls=[np.int64(item.replace(' ','')) if type(item) ==str and item.replace(' ','').replace('.','').isdigit() else item for item in ls ]
    elif row_type[row]=='float': 
        ls=[np.float64(item.replace(' ','')) if type(item) ==str and item.replace(' ','').replace('.','').isdigit() else item for item in ls ]
        # Convert non-fractions to integers. 
        ls=[np.int64(item) if item % 1 ==0 else item for item in ls]
    
    return ls, indx
