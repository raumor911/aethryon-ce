# CE: exporta el area de las caras seleccionadas por etiqueta (tag) a CSV.
# Uso en SketchUp de escritorio: selecciona y, en la consola Ruby,  load 'ruta/exportar_medidas.rb'
require 'csv'
module CEMedidas
  def self.recorrer(entidades, tr, etiqueta, filas)
    entidades.each do |e|
      propia = e.respond_to?(:layer) && e.layer.name != 'Layer0' && e.layer.name != 'Untagged' ? e.layer.name : etiqueta
      case e
      when Sketchup::Face
        filas << [propia, 'cara', nil, (e.area(tr) * 0.00064516).round(6)]
      when Sketchup::Group, Sketchup::ComponentInstance
        recorrer(e.definition.entities, tr * e.transformation, propia, filas)
      end
    end
    filas
  end

  def self.exportar
    sel = Sketchup.active_model.selection
    return UI.messagebox('Selecciona primero los objetos.') if sel.empty?
    ruta = UI.savepanel('Guardar medidas', '', 'medidas.csv')
    return unless ruta
    filas = recorrer(sel.to_a, Geom::Transformation.new, 'SIN ETIQUETA', [])
    CSV.open(ruta, 'w') do |csv|
      csv << %w[capa tipo longitud_m area_m2]
      filas.each { |f| csv << f }
    end
    UI.messagebox("#{filas.size} caras exportadas.")
  end
end
CEMedidas.exportar
