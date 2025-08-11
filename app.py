import speech_recognition as sr 
import playsound 
from gtts import gTTS 
import random
from time import ctime 
import webbrowser 
import ssl
import certifi
import time
import os 
from PIL import Image
import subprocess
import pyautogui 
import pyttsx3
import bs4 as bs
import urllib.request

class person:
    name = ''
    def setName(self, name):
        self.name = name

class asis:
    name = ''
    def setName(self, name):
        self.name = name


def there_exists(terms):
    
    for term in terms:
        if term in voice_data:
            return True

def engine_speak(text):
    text = str(text)
    engine.say(text)
    engine.runAndWait()

r = sr.Recognizer() # initialise a recogniser
# listen for audio and convert it to text:
def record_audio(ask=""):
    with sr.Microphone() as source: 
        if ask:
            engine_speak(ask)
        audio = r.listen(source, 5, 5)  
        print("Done Listening")
        voice_data = ''
        try:
            voice_data = r.recognize_google(audio) 
        except sr.UnknownValueError: #
            engine_speak('I did not get that')
        except sr.RequestError:
            engine_speak('Sorry, the service is down') 
        print(">>", voice_data.lower())
        return voice_data.lower()

def engine_speak(audio_string):
    audio_string = str(audio_string)
    tts = gTTS(text=audio_string, lang='en')
    r = random.randint(1,20000000)
    audio_file = 'audio' + str(r) + '.mp3'
    tts.save(audio_file) 
    playsound.playsound(audio_file) 
    print(asis_obj.name + ":", audio_string) 
    os.remove(audio_file)
def respond(voice_data):
    # 1: greeting
    if there_exists(['hey','hi','hello']):
        greetings = ["hey, how can I help you" + person_obj.name, "hey, what's up?" + person_obj.name, "I'm listening" + person_obj.name, "how can I help you?" + person_obj.name, "hello" + person_obj.name]
        greet = greetings[random.randint(0,len(greetings)-1)]
        engine_speak(greet)

    # 2: name
    if there_exists(["what is your name","what's your name","tell me your name"]):
        if person_obj.name:
            engine_speak("whats with my name ")
        else:
            engine_speak("My name is laadchat, can I know your name please?")

    if there_exists(["my name is","myself"]):
        person_name = voice_data.split("is")[-1].strip()
        engine_speak("okay, i will remember that " + person_name)
        person_obj.setName(person_name)  
    
    if there_exists(["your name should be"]):
        asis_name = voice_data.split("be")[-1].strip()
        engine_speak("okay, i will remember that my name is " + asis_name)
        asis_obj.setName(asis_name) 

    # 3: greeting
    if there_exists(["how are you","how are you doing"]):
        engine_speak("I'm very well, thanks for asking , what about you? " + person_obj.name)

    # 4: time
    if there_exists(["what's the time","tell me the time","what time is it"]):
        time = ctime().split(" ")[3].split(":")[0:2]
        if time[0] == "00":
            hours = '12'
        else:
            hours = time[0]
        minutes = time[1]
        time = hours + " hours and " + minutes + "minutes"
        engine_speak(time)

    # 5: search google
    if there_exists(["search for"]) and 'youtube' not in voice_data:
        search_term = voice_data.split("for")[-1]
        url = "https://google.com/search?q=" + search_term
        webbrowser.get().open(url)
        engine_speak("Here is what I found for" + search_term + "on google")

    # 6: search youtube
    if there_exists(["youtube"]):
        search_term = voice_data.split("for")[-1]
        url = "https://www.youtube.com/results?search_query=" + search_term
        webbrowser.get().open(url)
        engine_speak("Here is what I found for " + search_term + "on youtube")

    #7: get stock price
    if there_exists(["price of"]):
        search_term = voice_data.split("for")[-1]
        url = "https://google.com/search?q=" + search_term
        webbrowser.get().open(url)
        engine_speak("Here is what I found for " + search_term + " on google")
    
    # search for music
    if there_exists(["play music"]):
        search_term= voice_data.split("for")[-1]
        url="https://open.spotify.com/search/"+search_term
        webbrowser.get().open(url)
        engine_speak("You are listening to"+ search_term +"enjoy sir")

    #search for amazon.com
    if there_exists(["amazon.com"]):
        search_term = voice_data.split("for")[-1]
        url="https://www.amazon.in"+search_term
        webbrowser.get().open(url)
        engine_speak("here is what i found for"+search_term + "on amazon.com")

      #search for flipkart
    if there_exists(["flipkart.com"]):
        search_term = voice_data.split("for")[-1]
        url="https://www.flipkart.com/"+search_term
        webbrowser.get().open(url)
        engine_speak("here is what i found for"+search_term + "on flipkart.com")
         
    #make a note
    if there_exists(["make a note"]):
        search_term=voice_data.split("for")[-1]
        url="https://keep.google.com/#home"
        webbrowser.get().open(url)
        engine_speak("Here you can make notes")
        
    #open instagram
    if there_exists(["open instagram","want to have some fun time"]):
        search_term=voice_data.split("for")[-1]
        url="https://www.instagram.com/"
        webbrowser.get().open(url)
        engine_speak("opening instagram")
        
    #open twitter
    if there_exists(["open twitter"]):
        search_term=voice_data.split("for")[-1]
        url="https://twitter.com/"
        webbrowser.get().open(url)
        engine_speak("opening twitter")
        
    
    
    #9 weather
    if there_exists(["weather","tell me the weather report","whats the condition outside"]):
        search_term = voice_data.split("for")[-1]
        url = "https://www.google.com/search?sxsrf=ACYBGNSQwMLDByBwdVFIUCbQqya-ET7AAA%3A1578847393212&ei=oUwbXtbXDN-C4-EP-5u82AE&q=weather&oq=weather&gs_l=psy-ab.3..35i39i285i70i256j0i67l4j0i131i67j0i131j0i67l2j0.1630.4591..5475...1.2..2.322.1659.9j5j0j1......0....1..gws-wiz.....10..0i71j35i39j35i362i39._5eSPD47bv8&ved=0ahUKEwiWrJvwwP7mAhVfwTgGHfsNDxsQ4dUDCAs&uact=5"
        webbrowser.get().open(url)
        engine_speak("Here is what I found for on google")
    
    #open gmail
    if there_exists(["open my mail","gmail","check my email"]):
        search_term = voice_data.split("for")[-1]
        url="https://mail.google.com/mail/u/0/#inbox"
        webbrowser.get().open(url)
        engine_speak("here you can check your gmail")
    

    #10 stone paper scisorrs
    
    if there_exists(["game"]):
        voice_data = record_audio("choose among rock paper or scissor")
        moves=["rock", "paper", "scissor"]
    
        cmove=random.choice(moves)
        pmove=voice_data
        

        engine_speak("The computer chose " + cmove)
        engine_speak("You chose " + pmove)
        #engine_speak("hi")
        if pmove==cmove:
            engine_speak("the match is draw")
        elif pmove== "rock" and cmove== "scissor":
            engine_speak("Player wins")
        elif pmove== "rock" and cmove== "paper":
            engine_speak("Computer wins")
        elif pmove== "paper" and cmove== "rock":
            engine_speak("Player wins")
        elif pmove== "paper" and cmove== "scissor":
            engine_speak("Computer wins")
        elif pmove== "scissor" and cmove== "paper":
            engine_speak("Player wins")
        elif pmove== "scissor" and cmove== "rock":
            engine_speak("Computer wins")

    #11 toss a coin
    if there_exists(["toss","flip","coin"]):
        moves=["head", "tails"]   
        cmove=random.choice(moves)
        engine_speak("The computer chose " + cmove)

    #12 calc
    if there_exists(["plus","minus","multiply","divided by","power","+","-","*","/"]):
        opr = voice_data.split()[1]
        if opr == '+':
            engine_speak(int(voice_data.split()[0]) + int(voice_data.split()[2]))
        elif opr == '-':
            engine_speak(int(voice_data.split()[0]) - int(voice_data.split()[2]))
        elif opr == 'multiply':
            engine_speak(int(voice_data.split()[0]) * int(voice_data.split()[2]))
        elif opr == 'divided by':
            engine_speak(int(voice_data.split()[0]) / int(voice_data.split()[2]))
        elif opr == 'power':
            engine_speak(int(voice_data.split()[0]) ** int(voice_data.split()[2]))
        else:
            engine_speak("Wrong Operator")
        
    #13 screenshot
    if there_exists(["capture","my screen"," take screenshot"]):
        myScreenshot = pyautogui.screenshot()
        myScreenshot.save('E:\VIT\2nd Year\SEM 2\sdp\screenshots') 
        
        
    #open facebook
    if there_exists(["open my facebook","facebook","log in "]):
        search_term = voice_data.split("for")[-1]
        url="https://en-gb.facebook.com/"
        webbrowser.get().open(url)
        engine_speak("here you can log in to facebook")

    #google translate
    if there_exists(["open google translate","google translate","translate this word"]):
         search_term = voice_data.split("for")[-1]
         url="https://translate.google.co.in/"
         webbrowser.get().open(url)
         engine_speak("here you can translate any sentence or word")




    #open what's app
    if there_exists(["open what's app","what's app web","check messages"]):
         search_term = voice_data.split("for")[-1]
         url="https://web.whatsapp.com/"
         webbrowser.get().open(url)
         engine_speak("here you can check your what's app messages")

    #open google meet
    if there_exists(["open google meet","meet google","join a meet link"]):
         search_term = voice_data.split("for")[-1]
         url="https://meet.google.com/"
         webbrowser.get().open(url)
         engine_speak("here you can join your google meet")
    
    #open google drive
    if there_exists(["open google drive","google drive","check my files"]):
         search_term = voice_data.split("for")[-1]
         url="https://drive.google.com/drive/u/0/my-drive"
         webbrowser.get().open(url)
         engine_speak("here you can check your files on google drive")  

    #open google classroom
    if there_exists(["open google classroom","google classroom","check my work"]):
         search_term = voice_data.split("for")[-1]
         url="https://classroom.google.com/"
         webbrowser.get().open(url)
         engine_speak("here you can check your pending work")  
    
    #open google maps
    if there_exists(["open google maps","google maps","check this location"]):
         search_term = voice_data.split("for")[-1]
         url="https://maps.google.com/"
         webbrowser.get().open(url)
         engine_speak("here you can check any location and routes")  
         

       # open spotify
    if there_exists(["open my spotify", "spotify", "listen to"]):
        search_term = voice_data.split("for")[-1]
        url = "https://www.spotify.com/"
        webbrowser.get().open(url)
        engine_speak("Enjoy listening songs")

    # google snapchat
    if there_exists(["open snapchat", "snapchat", "take a selfie"]):
        search_term = voice_data.split("for")[-1]
        url = "https://www.snapchat.com/"
        webbrowser.get().open(url)
        engine_speak("here you  can take a selfie in various filters")

    # open what's app
    if there_exists(["open what's app", "what's app web", "check messages"]):
        search_term = voice_data.split("for")[-1]
        url = "https://web.whatsapp.com/"
        webbrowser.get().open(url)
        engine_speak("here you can check your what's app messages")

# open chrome
    if there_exists(["open chrome", "chrome", "search"]):
        search_term = voice_data.split("for")[-1]
        url = "https://chrome.google.com/"
        webbrowser.get().open(url)
        engine_speak("here you can search anything ")

# open swiggy
    if there_exists(["open swiggy"]):
        search_term = voice_data.split("for")[-1]
        url = "https://swiggy.com/"
        webbrowser.get().open(url)
        engine_speak("opening swiggy")

    # open Netflix
    if there_exists(["open netflix"]):
        search_term = voice_data.split("for")[-1]
        url = "https://netflix.com/"
        webbrowser.get().open(url)
        engine_speak("  you can watch Netflix now ")

    # Amazon prime
    if there_exists(["open amazon prime video"]):
        search_term = voice_data.split("for")[-1]
        url = "https://www.primevideo.com/"
        webbrowser.get().open(url)
        engine_speak(" this is amazon prime video , you can watch your favourite shows here, Enjoy! ")
    
    #open tinkercad
    if there_exists(["tinkercad"]):
        search_term=voice_data.split("for")[-1]
        url="https://www.tinkercad.com/"
        webbrowser.get().open(url)
        engine_speak("opening tinkercad")
 
    #open google Slides
    if there_exists(["google slides"]):
        search_term=voice_data.split("for")[-1]
        url="https://docs.google.com/presentation/u/0/?tgif=d"
        webbrowser.get().open(url)
        engine_speak("this is google slides, you can make presentation here")

    #open google Docs
    if there_exists(["google docs"]):
        search_term=voice_data.split("for")[-1]
        url="https://docs.google.com/"
        webbrowser.get().open(url)
        engine_speak("opening google docs")

    #open Scientific Calculator
    if there_exists(["scientific calculator"]):
        search_term=voice_data.split("for")[-1]
        url="https://www.calculator.net/"
        webbrowser.get().open(url)
        engine_speak("here you can do complex mathematical calculations")

    #open Linkdin
    if there_exists(["linkdin","open linkdin","connect me to professionals","show my connections"]):
        search_term=voice_data.split("for")[-1]
        url="https://www.linkedin.com/"
        webbrowser.get().open(url)
        engine_speak("make new professional connections worldwide")

    #open pdfdrive
    if there_exists(["pdf drive"]):
        search_term=voice_data.split("for")[-1]
        url="https://www.pdfdrive.com/"
        webbrowser.get().open(url)
        engine_speak("get various books and novels in pdf format")
        
    
    
    #14 to search wikipedia for definition
    if there_exists(["definition of"]):
        definition=record_audio("what do you need the definition of")
        url=urllib.request.urlopen('https://en.wikipedia.org/wiki/'+definition)
        soup=bs.BeautifulSoup(url,'lxml')
        definitions=[]
        for paragraph in soup.find_all('p'):
            definitions.append(str(paragraph.text))
        if definitions:
            if definitions[0]:
                engine_speak('im sorry i could not find that definition, please try a web search')
            elif definitions[1]:
                engine_speak('here is what i found '+definitions[1])
            else:
                engine_speak ('Here is what i found '+definitions[2])
        else:
                engine_speak("im sorry i could not find the definition for "+definition)

    if there_exists(["exit", "quit", "goodbye","stop"]):
        engine_speak("It was nice talking with you, Good bye and have a nice day")
        exit()
    
time.sleep(1)

person_obj = person()
asis_obj = asis()
asis_obj.name = 'dhorichaaat'
engine = pyttsx3.init()

while(1):
    voice_data = record_audio("Recording") # get the voice input
    print("Done")
    print("Q:", voice_data)
    respond(voice_data) # respond








Test.py
n, k = [int(s) for s in input().split()]
bahn = ['I'] * n
for i in range(k):
    left, right = [int(s) for s in input().split()]
    for j in range(left - 1, right):
        bahn[j] = '.'
print(''.join(bahn))
