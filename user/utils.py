'''
1. Find out the question paper layout
2. Remove pages that do not satisfy this layout
3. Find out the positions of question numbers
4. Check for any section information and extract accordingly
5. Extract snap shots of each questions bounded in a rectangle and arrange them in order

Gemini API KEY: AIzaSyB4GslzLDK4CfY-sTIU25T8btK6ZEe5hMk
'''

import fitz
import re
from time import sleep


def extract_bullet_pos(document: fitz.Document) -> dict:

    '''
    Extracts the coordinates of the question number bullet points.
    The pages which will not have any matches for the regex pattern will be ignored.
    '''

    coordinates = {}

    for page in document:

        results = page.get_text("words") # type: ignore
        pattern = re.compile(r"^\d+\.$")
        bullets = [x[:4] for x in results if pattern.match(x[4])]
        # list of tuples (x0,y0,x1,y1)
        if bullets != []:
            coordinates[page.number] = bullets 

    return coordinates


def detect_section_info(page: fitz.Page):

    results = page.get_text("blocks") # type: ignore
    pattern = re.compile(r"section..")
    for x in results:
        
        if pattern.search(x[4]):
            return x[:4]
        else:
            pass
    return None


def detect_footer(page: fitz.Page, lastquesY: float):

    results = page.get_text("blocks") # type: ignore
    footer = results[-1]
    if footer[1] > lastquesY:
        # y0 of footer is greater than the y0 of lastquestion
        # y0 being the y coordinate of the top left edge
        return footer[:4] # (x0, y0, x1, y1)
    else:
        return None


def get_layout(coordinates: dict):
    
    '''
    Finds out the overall layout of the question paper
    
    First it iterates over the keys and values (page numbers and bullet lists) of each pages
    Then for each page, we temporarily note the x coordinate of all the bullet elements
    Normally for single column page the question number bullets will lie in a single margin i.e
    they will have same top left x coordinates. For a double column page, we will have two chunks of bullets
    lying in two different margins (x coordinates). The redundant elements (false positives) will therefore be ignored.
    Then we form a column set having one or two x coordinates (margins)
    
    If the length is 2 -> a double column format page
    If the length is 1 -> a single column format page
    
    Now we have seperate arrays to store pages of single column and double column formats.
    If the length of single column page array is higher than the double one, the PDF will be considered of single column format.
    Else, double column format.
    '''
    
    single_column = []
    double_column = []

    for pagenum, bullets_list in coordinates.items():

        #TODO: Improve logic: check the number of occurances of x coordinates and put in ascending order
        x_coordinates = [coordinate[0] for coordinate in bullets_list]
        final_list = [coordinate for coordinate in bullets_list if x_coordinates.count(coordinate[0]) > 1]
        coordinates[pagenum] = final_list # redefine the value with the new list
        columns = {coordinate[0] for coordinate in final_list}
        
        if len(columns) == 2:
            double_column.append(pagenum)
        else:
            single_column.append(pagenum)

    if len(single_column) > len(double_column):
        
        print("PDF is of single column format")
        final_bullets_list = {x:coordinates[x] for x in single_column}
        
        return "single", final_bullets_list
    else:
        
        print("PDF is of double column format")
        final_bullets_list = {x:coordinates[x] for x in double_column}
        
        return "double", final_bullets_list
        

def extract_questions(pdftype: str, margins: dict, document: fitz.Document):
    #TODO: add langugage detection logic to skip translated pages

    '''
    Extracts questions from the pages as snapshots.
    
    First it checks the layout of the PDF file.
    
    If the file is in double column format, it will iterate over each page and finds out the column margins.
    Normally in each column the questions are laid out in uniform x coordinates so the value of the x coordinate
    can be considered as the margin of the column.

    Next the questions are divided based on whether they lie in the left or right column.
    Then it will check for any section information. Normally these blocks do not align with the margins taken out above
    so an estimate is made, if it is closer to the left margin then it is assumed to lie in left column else
    right column. When it's done, the arrays of both the columns are sorted in ascending order of their y coordinates.
    '''
    print("Extracting questions...")
    sleep(1)
    if pdftype == "double":

        for pagenum, bullets in margins.items(): # iterate over each page
            
            print("Starting from page", pagenum)
            sleep(1)
            columns = sorted({x[0] for x in bullets}) # sorted list of two x coordinates (margins)
            column_left = [] # questions column on the left
            column_right = [] # questions column on the right
            print("Column margins: ", columns)
            sleep(1)
            for x in bullets:

                if x[0] == columns[0]:
                    column_left.append(x)
                else:
                    column_right.append(x)

            section_block = detect_section_info(document[pagenum]) # check for any section block
            
            if section_block:
                print("Section block found!"); sleep(1)
                dist_left_margin = abs(section_block[0] - columns[0])
                dist_right_margin = abs(section_block[0] - columns[1])
                if dist_left_margin < dist_right_margin:
                    section_block = (columns[0],) + section_block[1:4]
                    column_left.append(section_block)
                    print("found it on left column")
                else:
                    section_block = (columns[1],) + section_block[1:4]
                    column_right.append(section_block)
                    print("found it on right column")
            
            column_right.sort(); column_left.sort() # sorts on the basis of y coordinates
            print("Starting from left column...")
            sleep(1)
            for index, question in enumerate(column_left):
                # by convention, the reading path is from the left column to the right column
                if column_left[-1] != question:
                    rectangle = fitz.Rect(
                        x0 = question[0],
                        y0 = question[1],
                        x1 = columns[1],
                        y1 = column_left[index + 1][1]
                    )
                else:
                    #TODO: check if there's additional text at the bottom of the question
                    footer = detect_footer(document[pagenum], question[1])
                    y1 = footer[1] if footer else document[pagenum].rect.y1
                    print("[+] Footer detected!")
                    rectangle = fitz.Rect(
                        x0 = question[0],
                        y0 = question[1],
                        x1 = columns[1],
                        y1 = y1
                    )
                picture = document[pagenum].get_pixmap(clip=rectangle)
                picture.save(f"questions/Pg-{pagenum}LQuestion-{index}.png")
                print(f"[+] Question-{index} Saved"); sleep(1)
            print("Starting from right column..."); sleep(1)
            for index, question in enumerate(column_right):
                
                if column_right[-1] != question:
                    rectangle = fitz.Rect(
                        x0 = question[0],
                        y0 = question[1],
                        x1 = document[pagenum].rect.x1,
                        y1 = column_right[index + 1][1]
                    )
                else:
                    
                    footer = detect_footer(document[pagenum], question[1])
                    y1 = footer[1] if footer else document[pagenum].rect.y1
                    print("[+] Footer detected!")
                    rectangle = fitz.Rect(
                        x0 = question[0],
                        y0 = question[1],
                        x1 = document[pagenum].rect.x1,
                        y1 = y1
                    )
                picture = document[pagenum].get_pixmap(clip=rectangle)
                picture.save(f"questions/Pg-{pagenum}RQuestion-{index}.png")
                print(f"[+] Question-{index} Saved"); sleep(1)
    else:
        for pagenum, tuples in margins.items():
            
            tuples.sort()            
            for index, question in enumerate(tuples):
                
                if tuples[-1] != question:
                    rectangle = fitz.Rect(
                        x0 = document[pagenum].rect.x0,
                        y0 = question[1],
                        x1 = document[pagenum].rect.x1,
                        y1 = tuples[index + 1][1]
                    ) 
                
                else:
                    #TODO: check if there is additional text block at the bottom
                    footer = detect_footer(document[pagenum], question[1])
                    y1 = footer[1] if footer else document[pagenum].rect.y1
                    
                    rectangle = fitz.Rect(
                        x0 = document[pagenum].rect.x0,
                        y0 = question[1],
                        x1 = document[pagenum].rect.x1,
                        y1 = y1
                    )
                picture = document[pagenum].get_pixmap(clip=rectangle)
                picture.save(f"Pg-{pagenum}Question-{index}.png")
