module Lab11.Database;
import std;



/***********************************************************************************************************************************
** Lab11.Database Module Private Implementation
***********************************************************************************************************************************/

/***** Local, Private Working Area *******/
namespace        // anonymous, unnamed namespace
{
  const std::locale & getLocale()
  {
    static const std::locale locality{ "en_US.UTF-8" };
    return locality;
  }


  struct CensusDataRow
  ///////////////////////// TO-DO (1) //////////////////////////////
  {
    std::string county;
    std::string state;
    unsigned    population;
    double      area;
    double      density;
    double      graduatePercentage;
  };
  /////////////////////// END-TO-DO (1) ////////////////////////////


  using CensusDataTable =
  ///////////////////////// TO-DO (2) //////////////////////////////
    std::vector<CensusDataRow>;
  /////////////////////// END-TO-DO (2) ////////////////////////////







  // Skip n fields, then extract the current field's data. This was presented in class.  See data_from_csv.cpp at
  // https://adcsuf-my.sharepoint.com/:f:/g/personal/tbettens_fullerton_edu/IgBoZjbUDRiiRowot1Ao4uWdAUTNByUaM2dAJ_NmJgKoM98?e=p1FFj3
  std::istream & getField( std::string & field,  unsigned skip = 0, std::istream & istm = std::cin)
  ///////////////////////// TO-DO (3) //////////////////////////////
  {
    // Each field in the file is wrapped in double quotes and followed by a comma (or a newline at the end of the row).
    // std::quoted reads one "quoted" field and removes the quotes, then ignore() throws away the separator after it.
    for( unsigned i = 0; i < skip; ++i ) {
      istm >> std::quoted( field );
      istm.ignore();
    }

    istm >> std::quoted( field );
    istm.ignore();
    return istm;
  }
  /////////////////////// END-TO-DO (3) ////////////////////////////








  const CensusDataTable & getCensusDataTable()
  {
    namespace fs = std::filesystem;

    // nested (Lambda) function named "initialize" that takes one parameter, a CSV filename, and returns a populated Census Data Table
    // Default data:  county_demographics.csv @ https://corgis-edu.github.io/corgis/csv/county_demographics/
    auto initialize = []( fs::path filename = "county_demographics.csv" ) -> CensusDataTable
    {
      // Named Constants for column indexes                                           // Spreadsheet column
      constexpr unsigned COUNTY              {  0 };                                  // A
      constexpr unsigned STATE               {  1 };                                  // B
      constexpr unsigned GRADUATE_PERCENTAGE {  5 };                                  // F
      constexpr unsigned AREA                { 24 };                                  // Y
      constexpr unsigned POPULATION          { 31 };                                  // AF
      // CensusDataRow.density is calculated as (population / area), not read from file



      ///////////////////////// TO-DO (4) //////////////////////////////
        /// This section is very similar (but not identical) to the example presented in class.  Adapt that example for this
        /// application. See data_from_csv.cpp at
        /// https://adcsuf-my.sharepoint.com/:f:/g/personal/tbettens_fullerton_edu/IgBoZjbUDRiiRowot1Ao4uWdAUTNByUaM2dAJ_NmJgKoM98?e=p1FFj3
      std::ifstream file{ filename };
      if( !file ) {
        throw std::runtime_error( std::format( "Unable to open census data file {}", filename.string() ) );
      }

      file.ignore( std::numeric_limits<std::streamsize>::max(), '\n' );          // skip the header row

      CensusDataTable table;
      std::string     county, state, graduates, area, population;

      // The number of fields to skip is the gap between the column we just read and the next column we want
      while( getField( county, COUNTY, file )
             && getField( state, STATE - COUNTY - 1, file )
             && getField( graduates, GRADUATE_PERCENTAGE - STATE - 1, file )
             && getField( area, AREA - GRADUATE_PERCENTAGE - 1, file )
             && getField( population, POPULATION - AREA - 1, file ) ) {
        file.ignore( std::numeric_limits<std::streamsize>::max(), '\n' );        // skip the rest of this row

        CensusDataRow row;
        row.county             = county;
        row.state              = state;
        row.population         = std::stoi( population );
        row.area               = std::stod( area );
        row.density            = row.population / row.area;
        row.graduatePercentage = std::stod( graduates );

        table.push_back( row );
      }

      return table;
      /////////////////////// END-TO-DO (4) ////////////////////////////
    };  // initialize(...)



    static const CensusDataTable data = initialize();                                 // static means the object is created and initialized just once (first time executed)
    return data;                                                                      // for the entire program.  Which means initialize() is called just once.  Every other
  }  // getCensusDataTable(...)                                                       // time getCensusDataTable() is called, it simply returns an alias (reference) to the data.
}  // anonymous, unnamed namespace









/***** Interface Implementation  *****/
namespace Database
{
  // Function show_most_densely_populated_county(...):  Displays the state, county, and density (people per square meter) of the USA
  // county with the highest density rounded to nearest whole person
  ///////////////////////// TO-DO (5) //////////////////////////////
  void show_most_densely_populated_county() {
    CensusDataTable const & counties{ getCensusDataTable() };

    CensusDataRow best = counties.at( 0 );
    for( const auto & county : counties ) {
      if( county.density > best.density ) {
        best = county;
      }
    }

    std::string message = std::format( getLocale(), "{}, {} has the highest population density at {:.0Lf} people per square meter",
                                       best.county, best.state, best.density );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (5) ////////////////////////////





  // Function show_least_densely_populated_county(...):  Displays the state, county, and density (people per square meter) of the
  // USA county with the lowest density rounded to nearest whole person
  ///////////////////////// TO-DO (6) //////////////////////////////
  void show_least_densely_populated_county() {
    CensusDataTable const & counties{ getCensusDataTable() };

    CensusDataRow best = counties.at( 0 );
    for( const auto & county : counties ) {
      if( county.density < best.density ) {
        best = county;
      }
    }

    std::string message = std::format( getLocale(), "{}, {} has the lowest population density at {:.0Lf} people per square meter",
                                       best.county, best.state, best.density );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (6) ////////////////////////////





  // Function show_county_with_the_most_people(...):  Displays the state, county, and number of people in the most populated USA
  // county
  ///////////////////////// TO-DO (7) //////////////////////////////
  void show_county_with_the_most_people() {
    CensusDataTable const & counties{ getCensusDataTable() };

    CensusDataRow best = counties.at( 0 );
    for( const auto & county : counties ) {
      if( county.population > best.population ) {
        best = county;
      }
    }

    std::string message = std::format( getLocale(), "{}, {} has the most people at {:L}", best.county, best.state, best.population );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (7) ////////////////////////////





  // Function show_county_with_the_fewest_people(...):  Displays the state, county, and number of people in the least populated USA
  // county
  ///////////////////////// TO-DO (8) //////////////////////////////
  void show_county_with_the_fewest_people() {
    CensusDataTable const & counties{ getCensusDataTable() };

    CensusDataRow best = counties.at( 0 );
    for( const auto & county : counties ) {
      if( county.population < best.population ) {
        best = county;
      }
    }

    std::string message = std::format( getLocale(), "{}, {} has the least people at {:L}", best.county, best.state, best.population );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (8) ////////////////////////////





  // Function show_largest_county_by_area(...):  Displays the state, county, and area (square meters) of the USA county with the
  // largest area rounded to nearest 1/100 square meter
  ///////////////////////// TO-DO (9) //////////////////////////////
  void show_largest_county_by_area() {
    CensusDataTable const & counties{ getCensusDataTable() };

    CensusDataRow best = counties.at( 0 );
    for( const auto & county : counties ) {
      if( county.area > best.area ) {
        best = county;
      }
    }

    std::string message = std::format( getLocale(), "{}, {} has the most area at {:.2Lf} square meters",
                                       best.county, best.state, best.area );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (9) ////////////////////////////





  // Function show_smallest_county_by_area(...):  Displays the state, county, and area (square meters) of the USA county with the
  // smallest area rounded to nearest 1/100 square meter
  ///////////////////////// TO-DO (10) //////////////////////////////
  void show_smallest_county_by_area() {
    CensusDataTable const & counties{ getCensusDataTable() };

    CensusDataRow best = counties.at( 0 );
    for( const auto & county : counties ) {
      if( county.area < best.area ) {
        best = county;
      }
    }

    std::string message = std::format( getLocale(), "{}, {} has the least area at {:.2Lf} square meters",
                                       best.county, best.state, best.area );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (10) ////////////////////////////





  // Function show_average_county_size_by_area(...):  Displays the average area (square meters) of a USA county rounded to nearest
  // 1/100 square meter
  ///////////////////////// TO-DO (11) //////////////////////////////
  void show_average_county_size_by_area() {
    CensusDataTable const & counties{ getCensusDataTable() };

    double totalArea = 0.0;
    for( const auto & county : counties ) {
      totalArea += county.area;
    }

    double      average = totalArea / counties.size();
    std::string message = std::format( getLocale(), "The average USA county area is {:.2Lf} square meters", average );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (11) ////////////////////////////





  // Function show_average_number_of_people_per_county(...):  Displays the average number of people per USA county rounded to
  // nearest whole person
  ///////////////////////// TO-DO (12) //////////////////////////////
  void show_average_number_of_people_per_county() {
    CensusDataTable const & counties{ getCensusDataTable() };

    double totalPeople = 0.0;
    for( const auto & county : counties ) {
      totalPeople += county.population;
    }

    double      average = totalPeople / counties.size();
    std::string message = std::format( getLocale(), "The average number of people per USA county is {:.0Lf} people per county",
                                       average );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (12) ////////////////////////////





  // Function show_total_number_of_people_in_USA(...):  Displays the number of people in the USA
  ///////////////////////// TO-DO (13) //////////////////////////////
  void show_total_number_of_people_in_USA() {
    CensusDataTable const & counties{ getCensusDataTable() };

    unsigned long long totalPeople = 0;
    for( const auto & county : counties ) {
      totalPeople += county.population;
    }

    std::string message = std::format( getLocale(), "The total number of people in the USA is {:L}", totalPeople );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (13) ////////////////////////////





  // Function show_county_with_largest_ratio_of_degreed_people(...):  Displays the state, county, and percentage of degreed people
  // of the USA county with the largest ratio of collage starters to graduates
  ///////////////////////// TO-DO (14) //////////////////////////////
  void show_county_with_largest_ratio_of_degreed_people() {
    CensusDataTable const & counties{ getCensusDataTable() };

    CensusDataRow best = counties.at( 0 );
    for( const auto & county : counties ) {
      if( county.graduatePercentage > best.graduatePercentage ) {
        best = county;
      }
    }

    std::string message = std::format( getLocale(), "{}, {} has the largest ratio of collage starters to graduates at {:.2Lf}%",
                                       best.county, best.state, best.graduatePercentage );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (14) ////////////////////////////





  // Function show_county_with_smallest_ratio_of_degreed_people(...):  Displays the state, county, and percentage of degreed people
  // of the USA county with the smallest ratio of collage starters to graduates
  ///////////////////////// TO-DO (15) //////////////////////////////
  void show_county_with_smallest_ratio_of_degreed_people() {
    CensusDataTable const & counties{ getCensusDataTable() };

    CensusDataRow best = counties.at( 0 );
    for( const auto & county : counties ) {
      if( county.graduatePercentage < best.graduatePercentage ) {
        best = county;
      }
    }

    std::string message = std::format( getLocale(), "{}, {} has the smallest ratio of collage starters to graduates at {:.2Lf}%",
                                       best.county, best.state, best.graduatePercentage );
    std::println( std::cout, "{}", message );
  }
  /////////////////////// END-TO-DO (15) ////////////////////////////
}  // namespace Database
