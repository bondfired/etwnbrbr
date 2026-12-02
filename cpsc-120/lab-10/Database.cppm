export module Lab10.Database;
import std;


/***********************************************************************************************************************************
** Lab10.Database Module Interface
***********************************************************************************************************************************/

// California county statistical database
export namespace Database
{
  void show_most_densely_populated_county();        // Displays the name and density (people per square mile) in the California county with the highest density rounded to nearest whole person
  void show_least_densely_populated_county();       // Displays the name and density (people per square mile) in the California county with the lowest density rounded to nearest whole person
  void show_county_with_the_most_people();          // Displays the name and number of people in the most populated California county
  void show_county_with_the_fewest_people();        // Displays the name and number of people in the least populated California county
  void show_largest_by_area_county();               // Displays the name and area (square miles) of the California county with the largest area rounded to nearest 1/100 square mile
  void show_smallest_by_area_county();              // Displays the name and area (square miles) of the California county with the smallest area rounded to nearest 1/100 square mile
  void show_average_county_size_by_area();          // Displays the average area (square miles) of a California county rounded to nearest 1/100 square mile
  void show_average_number_of_people_per_county();  // Displays the average number of people per California county rounded to nearest whole person
  void show_total_number_of_people_in_California(); // Displays the number of people in California
}









/***********************************************************************************************************************************
** Lab10.Database Module Private Implementation
***********************************************************************************************************************************/
// module : private;  // requires g++ 16.2 or greater, which is past our 16.0.1 cutoff

/***** Local, Private Working Area *******/
namespace
{
  std::locale locality{ "en_US.UTF-8" };


  // Unlike std::vector<T>, there is no std::matrix<T>.  So let's make one ...
  // Usage example:     myMatrix[row][column]
  //                 or
  //                    myMatrix.at(row).at(column)
  template <typename T>
  using Matrix = std::vector< std::vector<T> >;





  // Named Constants for column indexes
  const unsigned COUNTY     = 0;
  const unsigned AREA       = 1;
  const unsigned POPULATION = 2;

  const Matrix<std::string> countyDatabase
  {
//   County                Area (sq mi)    Population
//   [0]                   [1]             [2]
//  ============================================================
    {"Alameda",            "746.727264",   "1648556"},   // [ 0]
    {"Alpine",             "743.406638",   "1235"   },   // [ 1]
    {"Amador",             "606.008407",   "41259"  },   // [ 2]
    {"Butte",             "1677.815777",   "208309" },   // [ 3]
    {"Calaveras",         "1035.546618",   "46221"  },   // [ 4]
    {"Colusa",            "1156.731273",   "21917"  },   // [ 5]
    {"Contra Costa",       "748.022351",   "1161413"},   // [ 6]
    {"Del Norte",         "1014.706349",   "28100"  },   // [ 7]
    {"El Dorado",         "1788.850346",   "193221" },   // [ 8]
    {"Fresno",            "6011.140855",   "1013581"},   // [ 9]
    {"Glenn",             "1325.984802",   "28805"  },   // [10]
    {"Humboldt",          "3612.112424",   "136310" },   // [11]
    {"Imperial",          "4481.895739",   "179851" },   // [12]
    {"Inyo",             "10228.993250",   "18970"  },   // [13]
    {"Kern",              "8162.262188",   "917673" },   // [14]
    {"Kings",             "1391.728741",   "153443" },   // [15]
    {"Lake",              "1327.871916",   "68766"  },   // [16]
    {"Lassen",            "4721.239150",   "33159"  },   // [17]
    {"Los Angeles",       "4088.346936",   "9829544"},   // [18]
    {"Madera",            "2152.341788",   "159410" },   // [19]
    {"Marin",              "530.850854",   "260206" },   // [20]
    {"Mariposa",          "1461.927413",   "17147"  },   // [21]
    {"Mendocino",         "3513.105454",   "91305"  },   // [22]
    {"Merced",            "1977.808405",   "286461" },   // [23]
    {"Modoc",             "4202.675349",   "8661"   },   // [24]
    {"Mono",              "3130.789350",   "13247"  },   // [25]
    {"Monterey",          "3313.960573",   "437325" },   // [26]
    {"Napa",               "792.249029",   "136207" },   // [27]
    {"Nevada",             "974.896406",   "103487" },   // [28]
    {"Orange",             "799.095213",   "3167809"},   // [29]
    {"Placer",            "1499.944554",   "412300" },   // [30]
    {"Plumas",            "2613.538831",   "19915"  },   // [31]
    {"Riverside",         "7301.807440",   "2458395"},   // [32]
    {"Sacramento",         "993.261230",   "1588921"},   // [33]
    {"San Benito",        "1389.787033",   "66677"  },   // [34]
    {"San Bernardino",   "20106.213120",   "2194710"},   // [35]
    {"San Diego",         "4259.053925",   "3286069"},   // [36]
    {"San Francisco",       "47.296328",   "815201" },   // [37]
    {"San Joaquin",       "1426.298086",   "789410" },   // [38]
    {"San Luis Obispo",   "3323.111579",   "283159" },   // [39]
    {"San Mateo",          "455.256927",   "737888" },   // [40]
    {"Santa Barbara",     "2745.316134",   "446475" },   // [41]
    {"Santa Clara",       "1300.654245",   "1885508"},   // [42]
    {"Santa Cruz",         "446.128077",   "267792" },   // [43]
    {"Shasta",            "3852.102520",   "182139" },   // [44]
    {"Sierra",             "961.051325",   "3283"   },   // [45]
    {"Siskiyou",          "6347.321154",   "44118"  },   // [46]
    {"Solano",             "852.066701",   "451716" },   // [47]
    {"Sonoma",            "1590.211235",   "485887" },   // [48]
    {"Stanislaus",        "1516.361003",   "552999" },   // [49]
    {"Sutter",             "608.585595",   "99063"  },   // [50]
    {"Tehama",            "2957.851831",   "65498"  },   // [51]
    {"Trinity",           "3207.448176",   "16060"  },   // [52]
    {"Tulare",            "4841.709622",   "477054" },   // [53]
    {"Tuolumne",          "2275.413374",   "55810"  },   // [54]
    {"Ventura",           "1855.750255",   "839784" },   // [55]
    {"Yolo",              "1021.367052",   "216986" },   // [56]
    {"Yuba",               "643.702231",   "83421"  }    // [57]
  };


  // Calculates and returns the county's density as the population / area
  double density( const std::vector<std::string> & row)
  {
    ///////////////////////// TO-DO (1) //////////////////////////////
    return std::stod( row.at( POPULATION ) ) / std::stod( row.at( AREA ) );
    /////////////////////// END-TO-DO (1) ////////////////////////////
  }
}









/***** Interface Implementation  *****/
namespace Database
{
  // show_most_densely_populated_county:  Displays the name and density (people per square mile) in the California county with the
  // highest density rounded to nearest whole person
  ///////////////////////// TO-DO (2) //////////////////////////////
  void show_most_densely_populated_county() {
    std::vector<std::string> best = countyDatabase.at( 0 );
    for( const auto & county : countyDatabase ) {
      if( density( county ) > density( best ) ) {
        best = county;
      }
    }

    std::string message = std::format( locality, "{} County has the highest population density at {:.0Lf} people per square mile",
                                       best.at( COUNTY ), density( best ) );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (2) ////////////////////////////





  // show_least_densely_populated_county:  Displays the name and density (people per square mile) in the California county with the
  // lowest density rounded to nearest whole person
  ///////////////////////// TO-DO (3) //////////////////////////////
  void show_least_densely_populated_county() {
    std::vector<std::string> best = countyDatabase.at( 0 );
    for( const auto & county : countyDatabase ) {
      if( density( county ) < density( best ) ) {
        best = county;
      }
    }

    std::string message = std::format( locality, "{} County has the lowest population density at {:.0Lf} people per square mile",
                                       best.at( COUNTY ), density( best ) );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (3) ////////////////////////////





  // show_county_with_the_most_people:  Displays the name and number of people in the most populated California county
  ///////////////////////// TO-DO (4) //////////////////////////////
  void show_county_with_the_most_people() {
    std::vector<std::string> best = countyDatabase.at( 0 );
    for( const auto & county : countyDatabase ) {
      if( std::stoi( county.at( POPULATION ) ) > std::stoi( best.at( POPULATION ) ) ) {
        best = county;
      }
    }

    std::string message = std::format( locality, "{} County has the most people at {:L}",
                                       best.at( COUNTY ), std::stoi( best.at( POPULATION ) ) );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (4) ////////////////////////////





  // show_county_with_the_fewest_people:  Displays the name and number of people in the least populated California county
  ///////////////////////// TO-DO (5) //////////////////////////////
  void show_county_with_the_fewest_people() {
    std::vector<std::string> best = countyDatabase.at( 0 );
    for( const auto & county : countyDatabase ) {
      if( std::stoi( county.at( POPULATION ) ) < std::stoi( best.at( POPULATION ) ) ) {
        best = county;
      }
    }

    std::string message = std::format( locality, "{} County has the least people at {:L}",
                                       best.at( COUNTY ), std::stoi( best.at( POPULATION ) ) );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (5) ////////////////////////////





  // show_largest_by_area_county:  Displays the name and area (square miles) of the California county with the largest area rounded
  // to nearest 1/100 square mile
  ///////////////////////// TO-DO (6) //////////////////////////////
  void show_largest_by_area_county() {
    std::vector<std::string> best = countyDatabase.at( 0 );
    for( const auto & county : countyDatabase ) {
      if( std::stod( county.at( AREA ) ) > std::stod( best.at( AREA ) ) ) {
        best = county;
      }
    }

    std::string message = std::format( locality, "{} County has the most area at {:.2Lf} square miles",
                                       best.at( COUNTY ), std::stod( best.at( AREA ) ) );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (6) ////////////////////////////





  // show_smallest_by_area_county:  Displays the name and area (square miles) of the California county with the smallest area
  // rounded to nearest 1/100 square mile
  ///////////////////////// TO-DO (7) //////////////////////////////
  void show_smallest_by_area_county() {
    std::vector<std::string> best = countyDatabase.at( 0 );
    for( const auto & county : countyDatabase ) {
      if( std::stod( county.at( AREA ) ) < std::stod( best.at( AREA ) ) ) {
        best = county;
      }
    }

    std::string message = std::format( locality, "{} County has the least area at {:.2Lf} square miles",
                                       best.at( COUNTY ), std::stod( best.at( AREA ) ) );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (7) ////////////////////////////





  // show_average_county_size_by_area:  Displays the average area (square miles) of a California county rounded to nearest 1/100
  // square mile
  ///////////////////////// TO-DO (8) //////////////////////////////
  void show_average_county_size_by_area() {
    double totalArea = 0.0;
    for( const auto & county : countyDatabase ) {
      totalArea += std::stod( county.at( AREA ) );
    }

    double average = totalArea / countyDatabase.size();
    std::string message = std::format( locality, "The average California county area is {:.2Lf} square miles",
                                       average );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (8) ////////////////////////////





  // show_average_number_of_people_per_county:  Displays the average number of people per California county rounded to nearest whole
  // person
  ///////////////////////// TO-DO (9) //////////////////////////////
  void show_average_number_of_people_per_county() {
    double totalPeople = 0.0;
    for( const auto & county : countyDatabase ) {
      totalPeople += std::stoi( county.at( POPULATION ) );
    }

    double average = totalPeople / countyDatabase.size();
    std::string message = std::format( locality, "The average number of people per California county is {:.0Lf} people per county",
                                       average );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (9) ////////////////////////////





  // show_total_number_of_people_in_California:  Displays the number of people in California
  ///////////////////////// TO-DO (10) //////////////////////////////
  void show_total_number_of_people_in_California() {
    int totalPeople = 0;
    for( const auto & county : countyDatabase ) {
      totalPeople += std::stoi( county.at( POPULATION ) );
    }

    std::string message = std::format( locality, "The total number of people in California is {:L}",
                                       totalPeople );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (10) ////////////////////////////
}
