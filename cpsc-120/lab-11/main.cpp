import std;
import Lab11.Database;


namespace
{
  using Action = void(*)();                                                         // a function that can be called with no arguments and returns nothing
  // using Action = std::function< void() >;                                        // Considered and reject - too heavy for this particular application.  In general, the better choice
  void noop() {}                                                                    // no operation.  i.e., do nothing
}





int main()
{
  ///////////////////////// TO-DO (1) //////////////////////////////
  /// Define a structure with just two public members: "prompt" and "dispatch".  "prompt" is a string that holds the text of a menu
  /// prompt. "dispatch" (of type "Action") is the name of a function taking no parameters and returns nothing.
  ///
  /// Hint:  "Action" is an alias for a function taking no parameters and returns nothing and is defined above.
  ///
  /// Try this:  The type "std::string" certainly "works" for prompt's type, but consider instead the "std::string_view" optimizing
  ///            alternative.  std::string_view is a lightweight, non-owning view into a string-like sequence of characters. It
  ///            allows you to refer to a string without copying the data, making it efficient for read-only operations, like
  ///            displaying menu text.
  struct MenuItem {
    std::string_view prompt;
    Action           dispatch;
  };
  /////////////////////// END-TO-DO (1) ////////////////////////////



  // Note that std::array was chosen instead of std::vector.  Vectors are great when we don't know at design time how many elements
  // there will be.  But in this case, we do know.
  //
  // Take note that the template arguments of the array are not specified.  Both arrays and vectors require the type of elements
  // held in the container to be specified. Arrays go a step further and require the number of elements to also be specified.  But
  // in this case, we are initializing the array with specific data, and the type of that initialization data must exactly match the
  // element type specified for the array. Otherwise the compiler issues a fatal error.  But here's the thing:  If the compiler
  // knows what type the array elements should be by looking at the initialization data, why can't it just use the initialization
  // data's type?  Well, it can. This is called Constructor Template Argument Deduction (CTAD).  Vector, and many other types, can
  // do this too.
  //   https://en.cppreference.com/cpp/container/vector/deduction_guides
  //   https://en.cppreference.com/cpp/container/array/deduction_guides

  const std::array menu
  {
    ///////////////////////// TO-DO (2) //////////////////////////////
    ///                                                               COLUMNS
    ///                                                                   |
    /// Prompt                                                            |  Dispatched Function  (Action)                                |
    /// ------------------------------------------------------------------|---------------------------------------------------------------|
    /// example:
    /// YourStructureName{ "your prompt",                                    yourFunctionName                                            },    // ROWS
    MenuItem{ "Show most densely populated county",                          Database::show_most_densely_populated_county                },
    MenuItem{ "Show least densely populated county",                         Database::show_least_densely_populated_county               },
    MenuItem{ "Show county with largest college starter to graduate ratio",  Database::show_county_with_largest_ratio_of_degreed_people  },
    MenuItem{ "Show county with smallest college starter to graduate ratio", Database::show_county_with_smallest_ratio_of_degreed_people },
    MenuItem{ "Show county with the most people",                            Database::show_county_with_the_most_people                  },
    MenuItem{ "Show county with the fewest people",                          Database::show_county_with_the_fewest_people                },
    MenuItem{ "Show largest county by area",                                 Database::show_largest_county_by_area                       },
    MenuItem{ "Show smallest county by area",                                Database::show_smallest_county_by_area                      },
    MenuItem{ "Show average county size by area",                            Database::show_average_county_size_by_area                  },
    MenuItem{ "Show average number of people in a county",                   Database::show_average_number_of_people_per_county          },
    MenuItem{ "Show total number of people in the USA",                      Database::show_total_number_of_people_in_USA                },
    MenuItem{ "Exit",                                                        noop                                                        }
    /////////////////////// END-TO-DO (2) ////////////////////////////
  };




  unsigned const EXIT    { menu.size() - 1 };                                       // The last menu entry is reserved for Exit
  unsigned       response{ 0 };

  while( response != EXIT )
  {
    ///////////////////////// TO-DO (3) //////////////////////////////
      /// Display the menu of prompts while numbering each choice.  Then get and validate the operator's response (must be a number
      /// matching one of the numbered prompts displayed).  If the response is not valid, display the menu and ask again for another
      /// selection until a valid selection is made or until an extraction error occurs.
      ///
      ///
      /// After a valid menu option is selected, display to standard output a message indicating the selected action is being
      /// processed.  The message should look like
      ///    Processing:  {}"
      /// where {} is replaced with the text of the menu item selected
      ///
      ///
      /// Next, dispatch the action associated with the selected menu option
    do {
      for( unsigned i = 0; i < menu.size(); ++i ) {
        std::println( std::cout, "{:2} - {}", i, menu.at( i ).prompt );
      }

      if( !( std::cin >> response ) ) {   // non-numeric input (or end of input) acts like Exit
        response = EXIT;
      }
    } while( response > EXIT );

    std::println( std::cout, "\nProcessing:  {}", menu.at( response ).prompt );
    menu.at( response ).dispatch();
    /////////////////////// END-TO-DO (3) ////////////////////////////

    std::println( std::cout, "\n\n" );
  }
}















/***********************************************************************************************************************************
** Acknowledgements:  Special thanks goes to the Computer Science staff at CSUF, especially Michael Shafae, Keven Wortman, and all the
** other prior CPSC 120 instructors who this work is based on.
***********************************************************************************************************************************/

/***********************************************************************************************************************************
** (C) Copyright 2026 by Thomas Bettens. All Rights Reserved.
**
** DISCLAIMER: The participating authors at California State University's Computer Science Department have used their best efforts
** in preparing this code. These efforts include the development, research, and testing of the theories and programs to determine
** their effectiveness. The authors make no warranty of any kind, expressed or implied, with regard to these programs or to the
** documentation contained within. The authors shall not be liable in any event for incidental or consequential damages in
** connection with, or arising out of, the furnishing, performance, or use of these libraries and programs.  Distribution without
** written consent from the authors is prohibited.
***********************************************************************************************************************************/

/**************************************************
** Last modified:  18-JUL-2026
** Last Verified:  18-JUL-2026
** Verified with:  MS Visual Studio 2026 Version 18.7.2,  Compiler Version 19.51.36248 (/std:c++latest)
**                 GCC version 16.1.0 (-std=c++23 )
**                 Clang version 22.1.8 (-std=c++23 -stdlib=libc++)
***************************************************/
