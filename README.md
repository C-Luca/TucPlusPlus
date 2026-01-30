# TuC++
---------------------------------------------------------------------
The app was designed and developed by:
- Cuclea Luca - Nicolae
- Dan Andrei - Delian
- Gheboeanu Anita - Cristiana
- Leustean Andrei
- Szocs Luca

### Product Vision
For beginner programmers excited to learn how to code, who need a reliable and, most importantly, easy-to-use software without going through unnecessary steps, TuC++ is a coding IDE that values a user-friendly interface, accessibility for everyone, and customizability. Unlike most modern IDEs, which can be overwhelming and packed with features beginners won’t realistically use, our product aims to deliver a fun and intuitive coding experience for those at the start of their journey.

## User Stories

| ID | User story | Priority 
|----|-----------:|--------------------:|
| US-001 | As a user I want to be able to compile and run C++ code using the editor, on any windows computer, regardless of the local environment. | High | 
| US-002 | As a user I want to be able to run a complete powershell instance. | High | 
| US-003 | As a user I want to be able to fully customize my themes and design. | Medium | 
| US-004 | As a user I want to be able to easily create/import/export custom themes, both for shortcut configurations and for style. | Medium | 
| US-005 | As a developer I want to have tests for most of the components. | High | 
| US-006 | As a user I want to be able to open large files quickly, with highlighting and completions. | High | 
| US-007 | As a user I want to be able to have an exe which installs everything necessary to use the app. | High | 
| US-008 | As a user I want to be able to open PDFs in my editor. | Low | 
| US-009 | As a user I want to be able to use basic github commands through a visual interface. | Medium | 
| US-010 | As a user I want to save my curent window configuration so that it opens automatically when reopening the editor | Low |


## Architectural Description

Our project follows the software development model of a Monolithic Architecture. We have chosen this model due to its simplicity, ease of management and its lack of overhead between services (as we need to establish a seamless communication between the components).

In the development process of the application, we used:
- Python 3.12.2: Easy to use and familiar to each member of the team.
- PyQt5: Used for the general implementation of the app, from design to functionalities. Chosen due to its flexibility and ease of use.
- mingw Compiler: We tried using several different infrastructures, but this one proved to be the most versatile for our uses.
- Language Server Protocols: Used in app for retrieving completion and hover information through a series of requests and notifications. It's the fastest and the most reliable way to retrieve information regarding the structure of the C++ program.

Compared to the intermediate deliverable, we managed to refine and complete the proposed tasks. 

## QA

## Security Analysis

Since our project is built to be mainly offline (as it is an app where most of the files reside locally), almost all vulnerabilities are mitigated. The only possible threat would be constituted by the interactions with the LSP server and the AI Chatbot, by introducing malicious commands. The first one is being dealt with through checking that the message recieved corresponds to a predeterminted structure.

## Maintenance

Due to the modular approach we have taken in writing code, it is easy to maintain and upgrade. A team of experienced programmers can comfortably streamline the workflow and a bug for one is not a bug for all. 

## UML state diagram

![TuC++ state diagram](image-2.png)

## UML class diagram

![TuC++ class diagram](image-1.png)
