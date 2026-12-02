import std;
import Lab10.Database;


namespace
{
  void noop() {}                                                                    // no operation.  i.e., do nothing
}





int main()
{
  // Arrays "prompt" and "dispatch" are meant to be parallel arrays.  That is to say, each entry of both arrays must be keep in sync
  // with the other array.  There are stronger alternatives to enforcing this design constraint, but we haven't talked about them
  // yet.  For a preview, see main.cpp-alternative.
  //
  // Also note that std::arrays was chosen instead of std::vector.  Vectors are great when we don't know at design time how many
  // elements there will be.  But in this case, we do know.
  //
  // Take note that the template arguments of the arrays are not specified.  Both arrays and vectors require the type of elements to
  // be specified. Arrays go a step further and require the number of elements to also be specified.  But in this case, we are
  // initializing the arrays with specific data, and the type of initialization data must exactly match the element type specified
  // for the array. Otherwise the compiler issues a fatal error.  But here's the thing:  If the compiler knows what type the array
  // elements should be by looking at the initialization data, why can't it just use the initialization data's type?  Well, it can.
  // This is called Constructor Template Argument Deduction (CTAD).  Vector, and many other types, can do this too.
  //   https://en.cppreference.com/cpp/container/vector/deduction_guides
  //   https://en.cppreference.com/cpp/container/array/deduction_guides

  std::array prompt = { "Show most densely populated county",                       // Uses CTAD
                        "Show least densely populated county",
                        "Show county with the most people",
                        "Show county with the fewest people",
                        "Show largest by area county",
                        "Show smallest by area county",
                        "Show average county size by area",
                        "Show average number of people in a county",
                        "Show total number of people in California",
                        "Exit" };


  std::array dispatch ={ Database::show_most_densely_populated_county,              // Uses CTAD
                         Database::show_least_densely_populated_county,
                         Database::show_county_with_the_most_people,
                         Database::show_county_with_the_fewest_people,
                         Database::show_largest_by_area_county,
                         Database::show_smallest_by_area_county,
                         Database::show_average_county_size_by_area,
                         Database::show_average_number_of_people_per_county,
                         Database::show_total_number_of_people_in_California,
                         noop };



  unsigned const EXIT     = prompt.size() - 1;                                      // The last menu entry is reserved for Exit
  unsigned       response = 0;

  while( response != EXIT )
  {
    ///////////////////////// TO-DO (1) //////////////////////////////
      /// Display the menu of prompts while numbering each choice.  Then get and validate the operator's response (must be a number
      /// matching one of the numbered prompts displayed).  If the response is not valid, display the menu and ask again for another
      /// selection until a valid selection is made.
    do {
      for( unsigned i = 0; i < prompt.size(); ++i ) {
        std::println( std::cout, "{:2} - {}", i, prompt.at( i ) );
      }

      if( !( std::cin >> response ) ) {   // non-numeric input (or end of input) ends the program normally
        response = EXIT;
      }
    } while( response > EXIT );
    /////////////////////// END-TO-DO (1) ////////////////////////////

    std::println( std::cout, "\nProcessing:  {}", prompt.at(response) );

    dispatch.at( response )();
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
