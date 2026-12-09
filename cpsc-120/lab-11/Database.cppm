export module Lab11.Database;


/***********************************************************************************************************************************
** Lab11.Database Module Interface
***********************************************************************************************************************************/

// USA county statistical database
export namespace Database
{
  void show_most_densely_populated_county();                  // Displays the state, county, and density (people per square meter) of the USA county with the highest density rounded to nearest whole person
  void show_least_densely_populated_county();                 // Displays the state, county, and density (people per square meter) of the USA county with the lowest density rounded to nearest whole person
  void show_county_with_the_most_people();                    // Displays the state, county, and number of people in the most populated USA county
  void show_county_with_the_fewest_people();                  // Displays the state, county, and number of people in the least populated USA county
  void show_largest_county_by_area();                         // Displays the state, county, and area (square meters) of the USA county with the largest area rounded to nearest 1/100 square meter
  void show_smallest_county_by_area();                        // Displays the state, county, and area (square meters) of the USA county with the smallest area rounded to nearest 1/100 square meter
  void show_average_county_size_by_area();                    // Displays the average area (square meters) of a USA county rounded to nearest 1/100 square meter
  void show_average_number_of_people_per_county();            // Displays the average number of people per USA county rounded to nearest whole person
  void show_total_number_of_people_in_USA();                  // Displays the number of people in the USA
  void show_county_with_largest_ratio_of_degreed_people();    // Displays the state, county, and percentage of degreed people of the USA county with the largest ratio of collage starters to graduates
  void show_county_with_smallest_ratio_of_degreed_people();   // Displays the state, county, and percentage of degreed people of the USA county with the smallest ratio of collage starters to graduates
}
