[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/hLqvXyMi)
# SWE Project Group A-16

## Usage

Log in from the home page using the login button on the navigation bar. On the setup page, toggle or untoggle the "I'd like to lend a venue" button to create a patron or librarian account. If toggled, a librarian account is created; if untoggled, a patron account is created.

Once logged in, you can change your profile picture and create a collection through the modals accessible through the dropdown menu available by hovering over the profile icon on the right side of the navigation bar. If you are logged in to a librarian account, you can also create an item through a modal accessible through the same dropdown menu.

Through the dashboard page, you can navigate to pages showing the various items, collections, reservations, and requests using the navigation bar. You can navigate back to the home page by clicking on "VenueVendor" on the navigation bar.

### Requests and Reservations

To reserve an item as a patron, click on the "Request Reservation" button on an item card. On the first page, select a reason and a day, then click the "Continue" button. On the next page, select a time for your reservation through the dropdown menu, and click "Submit". Now, when you click on "Requests & Reservations" on the navigation bar, you should be able to see a pending reservation request under the "Reserve Requests" header.

To receive a reservation, a librarian must confirm it. When logged in to a librarian account, you can see pending reservation requests when you click on the "Requests & Reservations" tab on the navigation bar. There are two options: approve and deny. If approved, the reservation will go through, and the patron will be able to see it under the "Reserved Items" heading in the "Requests & Reservations" tab. The reservation can be canceled using the "Cancel" button, and the approved reservation request can be seen under the "Reserve Requests" header. Importantly, other patrons will not be able to reserve the item at the same time slot. If denied, the reservation will not go through, and the patron will be able to see the denied reservation request under the "Reserve Requests" header in the "Requests & Reservation" tab.

A similar system is used to request access to a private collection as a patron. You can request access to a private collection by clicking on the "Request Access" button on a collection card. This will create a pending request to access the collection which must be approved or denied by a librarian. Librarians can see pending access requests in the "Requests & Reservations" tab along with the option to approve or deny them. If approved, the patron will gain access to the collection and its items; if denied, the collection will remain private to the patron.
